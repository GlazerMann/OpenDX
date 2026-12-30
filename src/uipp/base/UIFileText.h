#ifndef DX_UI_FILE_TEXT_H
#define DX_UI_FILE_TEXT_H

#include <cstdio>
#include <cstring>
#include <memory>
#include <new>
#include <string>
#include <stdexcept>

// A returned buffer belongs to the caller (delete[]). A null result means
// that the file could not be completely read or allocated.
inline char *ReadUITextFile(const char *path)
{
    if (!path)
        return NULL;
    std::unique_ptr<FILE, int (*)(FILE *)> file(fopen(path, "r"), fclose);
    if (!file)
        return NULL;
    try {
        std::string text;
        char chunk[4096];
        size_t n;
        while ((n = fread(chunk, 1, sizeof(chunk), file.get())) != 0)
            text.append(chunk, n);
        if (ferror(file.get()))
            return NULL;
        if (fclose(file.release()) != 0)
            return NULL;
        char *result = new (std::nothrow) char[text.size() + 1];
        if (result)
            memcpy(result, text.c_str(), text.size() + 1);
        return result;
    } catch (const std::bad_alloc &) {
        return NULL;
    } catch (const std::length_error &) {
        return NULL;
    }
}
#endif
