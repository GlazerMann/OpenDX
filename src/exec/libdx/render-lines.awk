# SPDX-License-Identifier: MIT
# Convert CPP linemarkers to portable #line directives before each pass
# expands dollar separators. All pieces of a macro share its call site.
/^#[[:space:]]+[0-9]+[[:space:]]+"/ {
    line = $2
    file = $0
    sub(/^[^"]*"/, "", file)
    sub(/".*/, "", file)
    sub(/^.*\//, "", file)
    if (file ~ /\.c$/)
        file = template
    next
}
{
    if (line > 0 && (file == template || file == "triangles.h") && NF) {
        marker = sprintf("#line %d \"%s\"", line, file)
        print marker
        # Reset the location after each internal separator, even for the
        # last pass where the next consumer is the actual C compiler.
        n = split($0, fields, /\$/)
        for (i = 1; i <= n; i++) {
            if (i > 1 && fields[i] != "")
                print marker
            printf "%s%s", fields[i], (i < n ? "$\n" : "\n")
        }
    } else
        print
    line++
}
