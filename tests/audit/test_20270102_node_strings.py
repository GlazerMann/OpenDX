#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Compile the UI's actual node string builders with minimal stand-ins."""

import os
from pathlib import Path
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2] / "src/uipp/dxui"


def method(filename, signature):
    source = (ROOT / filename).read_text()
    start = source.index(signature)
    end = source.index("\n}", start) + 2
    return source[start:end]


STUBS = r"""
#include <cassert>
#include <cstring>
#include <memory>
#include <string>
#include <vector>
#define ASSERT assert
#define NUL(t) static_cast<t>(nullptr)
#define TRUE true
typedef bool boolean;

char *DuplicateString(const char *value) {
    char *result = new char[std::strlen(value) + 1];
    std::memcpy(result, value, std::strlen(value) + 1);
    return result;
}

struct Parameter {
    bool input, needed, dirty;
    int cache;
    std::string value;
    bool isInput() { return input; }
    bool isNeededValue(bool ignoreDirty = true) {
        return needed && (ignoreDirty || dirty);
    }
    int getCacheability() { return cache; }
    const char *getValueString() { return value.c_str(); }
    void clearDirty() { dirty = false; }
};

struct List {
    std::vector<Parameter> entries;
    void *getElement(int i) { return &entries.at(i - 1); }
    int getSize() { return static_cast<int>(entries.size()); }
};
struct ListIterator {
    List *list;
    int i;
    explicit ListIterator(List &l) : list(&l), i(0) {}
    void setList(List &l) { list = &l; i = 0; }
    void *getNext() {
        return i < list->getSize() ? list->getElement(++i) : nullptr;
    }
};
struct Network {
    bool macro = false;
    std::string prefix = "main_";
    bool isMacro() { return macro; }
    const char *getPrefix() { return prefix.c_str(); }
};
struct DXPacketIF {
    enum { FOREGROUND };
    std::vector<std::string> sent;
    void send(int type, const char *message) {
        assert(type == FOREGROUND);
        sent.emplace_back(message);
    }
};
struct Application {
    DXPacketIF *packet = nullptr;
    DXPacketIF *getPacketIF() { return packet; }
} application;
Application *theDXApplication = &application;

struct Node {
    Network networkStorage;
    Network *network = &networkStorage;
    List inputParameters, outputParameters;
    std::string name = "Example";
    int instanceNumber = 7;
    int prepared = 0;

    int getInputCount() { return inputParameters.getSize(); }
    int getOutputCount() { return outputParameters.getSize(); }
    Parameter *getInputParameter(int i) {
        return static_cast<Parameter *>(inputParameters.getElement(i));
    }
    Parameter *getOutputParameter(int i) {
        return static_cast<Parameter *>(outputParameters.getElement(i));
    }
    int getInstanceNumber() { return instanceNumber; }
    int getNodeCacheability() { return 1; }
    const char *getNameString() { return name.c_str(); }
    const char *getInputValueString(int i) {
        return getInputParameter(i)->getValueString();
    }
    const char *getOutputValueString(int i) {
        return getOutputParameter(i)->getValueString();
    }
    void prepareToSendValue(int, Parameter *) { ++prepared; }
    virtual std::string parameterNameLvalue(Parameter *, const char *, int);
    char *outputParameterNamesString(const char *);
    char *ioValueString(List *, int, const char *);
    virtual char *inputValueString(int i, const char *prefix) {
        return ioValueString(&inputParameters, i, prefix);
    }
    virtual char *outputValueString(int i, const char *prefix) {
        return ioValueString(&outputParameters, i, prefix);
    }
    char *valuesString(const char *);
    boolean sendValues(boolean);
};
typedef Node ToggleNode;
struct ResetNode : ToggleNode {
    bool set = true;
    std::string reset = "0";
    bool isSet() { return set; }
    char *getResetValue() { return DuplicateString(reset.c_str()); }
    std::string parameterNameLvalue(Parameter *, const char *, int) override;
};
struct DisplayNode : Node {
    bool userSpecifiedWhere = false;
    const char *title = nullptr;
    int getDepth() { return 24; }
    const char *getTitle() { return title; }
    char *inputValueString(int, const char *) override;
};
"""

CHECKS = r"""
static void expect(char *actual, const std::string &expected) {
    std::unique_ptr<char[]> owned(actual);
    assert(owned && owned.get() == expected);
}
int main() {
    Node node;
    assert(node.outputParameterNamesString("main_") == nullptr);
    assert(node.valuesString("main_") == nullptr);
    node.inputParameters.entries = {
        {true, true, true, 1, "42"}, {true, false, true, 1, "unused"}
    };
    node.outputParameters.entries = {
        {false, true, true, 1, "1"}, {false, true, true, 0, "2"}
    };

    expect(node.outputParameterNamesString("main_"),
           "main_Example_7_out_1,\nmain_Example_7_out_2[cache: 0]");
    assert(node.inputValueString(2, "main_") == nullptr);
    const std::string inputs = "main_Example_7_in_1 = 42;\n";
    const std::string outputs =
        "main_Example_7_out_1 = 1;\nmain_Example_7_out_2 = 2;\n";
    expect(node.valuesString("main_"), inputs + outputs);
    node.network->macro = true;
#ifdef STATIC_MACROS
    expect(node.valuesString("main_"), outputs);
#else
    expect(node.valuesString("main_"), inputs + outputs);
#endif
    node.network->macro = false;

    assert(node.sendValues(false) && node.prepared == 0);
    DXPacketIF packet;
    application.packet = &packet;
    assert(node.sendValues(false));
    assert(packet.sent.size() == 1 && packet.sent[0] ==
           "main_Example_7_in_1, main_Example_7_out_1, main_Example_7_out_2 = 42, 1, 2;");
    assert(node.prepared == 3);
    assert(!node.getInputParameter(1)->dirty);
    assert(node.getInputParameter(2)->dirty);
    assert(!node.getOutputParameter(1)->dirty);
    assert(!node.getOutputParameter(2)->dirty);
    assert(node.sendValues(false) && packet.sent.size() == 1);
    assert(node.sendValues(true) && packet.sent.size() == 2);

    // Verify lossless formatting at various ordinary serialization sizes.
    for (size_t length : {size_t(0), size_t(32), size_t(512), size_t(4096)}) {
        node.network->prefix.assign(length, 'p');
        node.name = "Example";
        node.getInputParameter(1)->value.assign(length + 1, '8');
        const std::string base = node.network->prefix + "Example_7_";
        expect(node.valuesString(node.network->prefix.c_str()),
               base + "in_1 = " + node.getInputParameter(1)->value + ";\n"
               + base + "out_1 = 1;\n" + base + "out_2 = 2;\n");
        expect(node.outputParameterNamesString(node.network->prefix.c_str()),
               base + "out_1,\n" + base + "out_2[cache: 0]");
        assert(node.sendValues(true));
        assert(packet.sent.back() == base + "in_1, " + base + "out_1, "
               + base + "out_2 = " + node.getInputParameter(1)->value + ", 1, 2;");
    }
    node.network->macro = true;
    assert(node.sendValues(true));
#ifdef STATIC_MACROS
    assert(packet.sent.back() == node.network->prefix + "Example_7_out_1, "
           + node.network->prefix + "Example_7_out_2 = 1, 2;");
#endif

    ResetNode reset;
    reset.name = "Reset";
    reset.outputParameters.entries = {
        {false, true, true, 1, "1"}, {false, true, true, 1, "2"}
    };
    reset.inputParameters.entries = {{true, true, true, 1, "0"}};
    reset.reset = "{ 2 4 6 }";
    expect(reset.outputValueString(1, "main_"),
           "main_Reset_7_out_1[oneshot:{ 2 4 6 }] = 1;");
    expect(reset.outputValueString(2, "main_"), "main_Reset_7_out_2 = 2;");
    expect(reset.inputValueString(1, "main_"), "main_Reset_7_in_1 = 0;");
    assert(reset.sendValues(true));
    assert(packet.sent.back() ==
           "main_Reset_7_in_1, main_Reset_7_out_1[oneshot:{ 2 4 6 }], main_Reset_7_out_2 = 0, 1, 2;");
    reset.reset = "{ " + std::string(512, '1') + " }";
    expect(reset.outputValueString(1, "main_"),
           "main_Reset_7_out_1[oneshot:" + reset.reset + "] = 1;");
    reset.set = false;
    expect(reset.outputValueString(1, "main_"), "main_Reset_7_out_1 = 1;");

    DisplayNode display;
    display.name = "Display";
    display.inputParameters.entries = {
        {true, true, true, 1, "0"}, {true, true, true, 1, "1"},
        {true, true, true, 1, "\"user window\""}
    };
    expect(display.inputValueString(3, "main_"), "main_Display_7_in_3 = \"X24,,\";");
    display.title = "My display";
    expect(display.inputValueString(3, "main_"),
           "main_Display_7_in_3 = \"X24,,My display\";");
    std::string title(512, 't');
    display.title = title.c_str();
    expect(display.inputValueString(3, "main_"),
           "main_Display_7_in_3 = \"X24,," + title + "\";");
    display.userSpecifiedWhere = true;
    expect(display.inputValueString(3, "main_"),
           "main_Display_7_in_3 = \"user window\";");
    expect(display.inputValueString(1, "main_"), "main_Display_7_in_1 = 0;");
}
"""


def main():
    definitions = [
        ("Node.C", "char *Node::outputParameterNamesString("),
        ("Node.C", "std::string Node::parameterNameLvalue("),
        ("Node.C", "char *Node::ioValueString("),
        ("Node.C", "char *Node::valuesString("),
        ("Node.C", "boolean Node::sendValues("),
        ("ResetNode.C", "std::string ResetNode::parameterNameLvalue("),
        ("DisplayNode.C", "char *DisplayNode::inputValueString("),
    ]
    code = STUBS + "\n" + "\n".join(method(*entry) for entry in definitions) + CHECKS
    flags = shlex.split(os.environ.get("CFLAGS", ""))
    compiler = shlex.split(os.environ.get("CXX", "c++"))
    with tempfile.TemporaryDirectory() as temp:
        exe = Path(temp) / "node_strings"
        for macro in ([], ["-DSTATIC_MACROS"]):
            subprocess.run(
                [*compiler, "-std=c++11", *flags, *macro, "-x", "c++", "-",
                 "-o", str(exe)],
                input=code, text=True, check=True,
            )
            subprocess.run([str(exe)], check=True, timeout=30)
    print("Node string formatting checks passed in both macro modes")


if __name__ == "__main__":
    main()
