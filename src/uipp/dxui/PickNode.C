/***********************************************************************/
/* Open Visualization Data Explorer                                    */
/* (C) Copyright IBM Corp. 1989,1999                                   */
/* ALL RIGHTS RESERVED                                                 */
/* This code licensed under the                                        */
/*    "IBM PUBLIC LICENSE - Open Visualization Data Explorer"          */
/***********************************************************************/

#include <dxconfig.h>
#include <string>
#include <limits.h>
#include <errno.h>
#include <stdlib.h>
#include <ctype.h>
#include <stdio.h>
#include <string.h>
#include "../base/defines.h"




#include "PickNode.h"
#include "ImageNode.h"
#include "Network.h"
#include "Parameter.h"
#include "ErrorDialogManager.h"
#include "ImageWindow.h"
#include "ListIterator.h"

#define PICK_NAME 1
#define PICK_FROM 2
#define PICK_PTS  3
#define PICK_INDEX 4

PickNode::PickNode(NodeDefinition *nd, Network *net, int instnc) :
    ProbeNode(nd, net, instnc)
{
}

PickNode::~PickNode()
{
    ImageWindow *iw;
    List *l = this->getNetwork()->getImageList();
    ListIterator iter(*l);
    while ( (iw = (ImageWindow*)iter.getNext()) ) 
        iw->deletePick(this);
}

boolean PickNode::initialize()
{
    char string[64];
    sprintf(string, "%s_%d", this->getNameString(), this->getInstanceNumber());
    this->setLabelString((const char *) string);

    this->setInputValue(PICK_NAME, this->getLabelString(), 
			DXType::UndefinedType, FALSE);
    return TRUE;
}

void PickNode::initializeAfterNetworkMember()
{
    //
    // This stuff is done after the node is in the network to help out
    // ImageWindow and ViewControlDialog
    //
    ImageWindow *iw;
    List *l = this->getNetwork()->getImageList();
    ListIterator iter(*l);
    while ( (iw = (ImageWindow*)iter.getNext()) ) 
        iw->addPick(this);
}

char *PickNode::valuesString(const char *prefix)
{
    return Node::valuesString(prefix);
}

char *PickNode::netNodeString(const char *prefix)
{
    return Node::netNodeString(prefix);
}

boolean PickNode::setLabelString(const char *label)
{
    boolean result = this->Node::setLabelString(label);
    ImageWindow *iw;
    List *l = this->getNetwork()->getImageList();
    ListIterator iter(*l);
    while ( (iw = (ImageWindow*)iter.getNext()) ) 
        iw->changePick(this);
    return result;
}
//
// Determine if this node is of the given class.
//
boolean PickNode::isA(Symbol classname)
{
    Symbol s = theSymbolManager->registerSymbol(ClassPickNode);
    if (s == classname)
	return TRUE;
    else
	return this->ProbeNode::isA(classname);
}

static bool insertPickPoint(std::string &out, const char *value, int cursor,
                            const char *point)
{
    out = "{";
    if (value && *value && strcmp(value, "NULL") != 0) {
        const char *end = strchr(value, '}');
        if (!end || cursor < -1)
            return false;
        const char *term = strchr(value, '[');
        if (cursor == -1 && term && term < end) {
            out.assign(value, end - value);
            out += ',';
            term = NULL;
        }
        for (int i = 0; i < cursor; ++i) {
            if (!term || term >= end)
                return false;
            const char *last = strchr(term, ']');
            if (!last || last >= end)
                return false;
            out.append(term, last - term + 1);
            out += ',';
            term = strchr(last + 1, '[');
        }
        out += point;
        if (term && term < end) {
            out += ',';
            out += term;
            return true;
        }
    } else {
        out += point;
    }
    out += '}';
    return true;
}

void PickNode::setCursorValue(int cursor, double x, double y, double /* z ignored */)
{
    char point[100];
    int n = snprintf(point, sizeof(point), "[%g, %g]", x, y);
    if (n < 0 || (size_t)n >= sizeof(point))
        return;

    const char *value = this->isInputDefaulting(PICK_PTS) ?
        NULL : this->getInputValueString(PICK_PTS);
    std::string updated;
    if (!insertPickPoint(updated, value, cursor, point))
        return;
    this->incrementIndex();
    this->setInputValue(PICK_PTS, updated.c_str());
}

void PickNode::resetCursor()
{
    if (this->isInputDefaulting(PICK_PTS))
	return;
    const char *v = this->getInputValueString(PICK_PTS);
    if (*v == '\0' || EqualString(v, "NULL"))
	return;
    this->incrementIndex();
    this->setInputValueQuietly(PICK_PTS, "NULL");
}

static bool nextPickIndex(const char *text, int &next)
{
    if (!text)
        return false;
    char *end;
    errno = 0;
    long index = strtol(text, &end, 10);
    if (errno == ERANGE || end == text || index < INT_MIN || index >= INT_MAX)
        return false;
    while (isspace(static_cast<unsigned char>(*end)))
        ++end;
    if (*end)
        return false;
    next = static_cast<int>(index) + 1;
    return true;
}

void PickNode::incrementIndex()
{
    if (this->isInputDefaulting(PICK_INDEX))
	this->setInputValue(PICK_INDEX, "0");
    else
    {
        int next;
        if (!nextPickIndex(this->getInputValueString(PICK_INDEX), next))
            return;
        const std::string value = std::to_string(next);
        this->setInputValueQuietly(PICK_INDEX, value.c_str(), DXType::UndefinedType);
    }
}

void PickNode::pickFrom(Node *n)
{
    if (n)
	this->setInputValueQuietly(PICK_FROM,
				   ((ImageNode*)n)->getPickIdentifier());
    else
    {
	this->setInputValueQuietly(PICK_FROM, "NULL");
	this->setInputValueQuietly(PICK_PTS, "NULL");
    }
}


 

