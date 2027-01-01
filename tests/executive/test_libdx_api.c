/* SPDX-License-Identifier: MIT */
#include <dx/dx.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CHECK(condition)                                                     \
    do {                                                                     \
        if (!(condition)) {                                                  \
            fprintf(stderr, "%s:%d: %s failed\n", __func__, __LINE__,         \
                    #condition);                                             \
            if (DXGetError() != ERROR_NONE)                                  \
                fprintf(stderr, "%s\n", DXGetErrorMessage());                \
            exit(EXIT_FAILURE);                                              \
        }                                                                    \
    } while (0)

static void check_point(Point actual, Point expected)
{
    CHECK(fabs(actual.x - expected.x) < 1e-5);
    CHECK(fabs(actual.y - expected.y) < 1e-5);
    CHECK(fabs(actual.z - expected.z) < 1e-5);
}

static void connectivity_and_cofactors(void)
{
    for (int i = 0; i < 8; ++i) {
        Quadrilateral q = DXQuad(i, i + 2, i + 1, i + 3);
        Tetrahedron t = DXTetra(i + 3, i, i + 2, i + 1);
        CHECK(q.p == i && q.q == i + 2 && q.r == i + 1 && q.s == i + 3);
        CHECK(t.p == i + 3 && t.q == i && t.r == i + 2 && t.s == i + 1);
    }

    /* The cofactor matrix also exists for singular transforms. */
    for (int z = -2; z <= 2; ++z) {
        Matrix m = DXScale(2, 3, z);
        m.b[0] = 7;
        Matrix normal = DXAdjointTranspose(m);
        check_point(DXApply(DXPt(0, 0, 0), normal), DXPt(0, 0, 0));
        check_point(DXApply(DXPt(1, 2, 3), normal), DXPt(3 * z, 4 * z, 18));
    }
}

static void vectors_and_matrices(void)
{
    Vector v = DXVec(3, 4, 0);
    Vector w = DXVec(2, 0, 1);
    Matrix scale = DXScale(2, 3, 4);
    Matrix translate = DXTranslate(DXVec(1, -2, 3));
    Matrix transform = DXConcatenate(scale, translate);
    Point p = DXPt(1, 2, -1);
    double quarter_turn = acos(-1.0) / 2;

    CHECK(DXDot(v, w) == 6);
    CHECK(DXLength(v) == 5);
    check_point(DXNormalize(v), DXVec(0.6, 0.8, 0));
    check_point(DXAdd(v, w), DXVec(5, 4, 1));
    check_point(DXSub(v, w), DXVec(1, 4, -1));
    check_point(DXNeg(w), DXVec(-2, 0, -1));
    check_point(DXMin(v, w), DXVec(2, 0, 0));
    check_point(DXMax(v, w), DXVec(3, 4, 1));
    check_point(DXMul(w, 2), DXVec(4, 0, 2));
    check_point(DXDiv(w, 2), DXVec(1, 0, 0.5));
    check_point(DXCross(v, w), DXVec(4, -3, -8));
    CHECK(DXDeterminant(scale) == 24);
    check_point(DXApply(p, transform), DXPt(3, 4, -1));
    check_point(DXApply(DXApply(p, transform), DXInvert(transform)), p);
    check_point(DXApply(DXVec(0, 1, 0), DXRotateX(quarter_turn)), DXVec(0, 0, 1));
    check_point(DXApply(DXVec(0, 0, 1), DXRotateY(quarter_turn)), DXVec(1, 0, 0));
    check_point(DXApply(DXVec(1, 0, 0), DXRotateZ(quarter_turn)), DXVec(0, 1, 0));
}

static void explicit_array(void)
{
    int shape[] = {2};
    short data[] = {3, -4, 5, 6, 7, 8};
    Array a = DXNewArrayV(TYPE_SHORT, CATEGORY_REAL, 1, shape);
    CHECK(a && DXAllocateArray(a, 10));
    CHECK(DXAddArrayData(a, 0, 3, data));
    CHECK(DXTypeCheckV(a, TYPE_SHORT, CATEGORY_REAL, 1, shape));
    CHECK(DXGetItemSize(a) == 2 * sizeof(short));
    CHECK(DXTrimItems(a, 2));
    CHECK(DXTrim(a));

    int items = 0;
    CHECK(DXGetArrayInfo(a, &items, NULL, NULL, NULL, NULL) && items == 2);
    short *local = DXGetArrayDataLocal(a);
    CHECK(local && memcmp(local, data, 4 * sizeof(short)) == 0);
    CHECK(DXFreeArrayDataLocal(a, local));

    ArrayHandle handle = DXCreateArrayHandle(a);
    short entry[2];
    CHECK(handle);
    short *value = DXCalculateArrayEntry(handle, 1, entry);
    CHECK(value && value[0] == 5 && value[1] == 6);
    CHECK(DXFreeArrayHandle(handle));
    CHECK(DXDelete((Object)a));
}

static void compact_array_handles(void)
{
    float origin = 1.5f, delta = 0.5f, constant = 3.25f, scratch;
    Array regular = (Array)DXNewRegularArray(TYPE_FLOAT, 1, 5, &origin, &delta);
    Array repeat = (Array)DXNewConstantArray(5, &constant, TYPE_FLOAT, CATEGORY_REAL, 0);
    Array path = (Array)DXNewPathArray(5);
    CHECK(regular && repeat && path);
    CHECK(DXGetArrayClass(regular) == CLASS_REGULARARRAY);
    CHECK(DXGetArrayClass(repeat) == CLASS_CONSTANTARRAY);
    CHECK(DXGetArrayClass(path) == CLASS_PATHARRAY);

    int n;
    float first, step;
    CHECK(DXGetRegularArrayInfo((RegularArray)regular, &n, &first, &step));
    CHECK(n == 5 && first == origin && step == delta);
    CHECK(DXQueryConstantArray(repeat, &n, &first));
    CHECK(n == 5 && first == constant);
    CHECK(*(float *)DXGetConstantArrayData(repeat) == constant);
    CHECK(DXGetPathArrayInfo((PathArray)path, &n) && n == 5);
    CHECK(DXSetPathOffset((PathArray)path, 7));
    CHECK(DXGetPathOffset((PathArray)path, &n) && n == 7);

    ArrayHandle rh = DXCreateArrayHandle(regular);
    ArrayHandle ch = DXCreateArrayHandle(repeat);
    ArrayHandle ph = DXCreateArrayHandle(path);
    CHECK(rh && ch && ph);
    for (int i = 0; i < 5; ++i) {
        float *r = DXCalculateArrayEntry(rh, i, &scratch);
        CHECK(r && *r == origin + i * delta);
        float *c = DXCalculateArrayEntry(ch, i, &scratch);
        CHECK(c && *c == constant);
    }
    for (int i = 0; i < 4; ++i) {
        int pair[2];
        int *p = DXCalculateArrayEntry(ph, i, pair);
        CHECK(p && p[0] == i && p[1] == i + 1);
    }
    CHECK(DXFreeArrayHandle(rh) && DXFreeArrayHandle(ch) && DXFreeArrayHandle(ph));
    CHECK(DXDelete((Object)regular) && DXDelete((Object)repeat) && DXDelete((Object)path));
}


static void byte_array_arithmetic(void)
{
    /* Intermediate i*delta can exceed signed-byte range even when the
     * final result is valid. Check both compact and expanded access. */
    signed char origin = -128, delta = 127;
    signed char scratch;
    Array a = (Array)DXNewRegularArray(TYPE_BYTE, 1, 3, &origin, &delta);
    CHECK(a);
    ArrayHandle h = DXCreateArrayHandle(a);
    CHECK(h);
    const signed char *entry = DXCalculateArrayEntry(h, 2, &scratch);
    CHECK(entry && *entry == 126);
    CHECK(DXFreeArrayHandle(h));
    const signed char *values = DXGetArrayData(a);
    CHECK(values && values[0] == -128 && values[1] == -1 && values[2] == 126);
    DXDelete((Object)a);

    origin = 127;
    delta = -127;
    a = (Array)DXNewRegularArray(TYPE_BYTE, 1, 3, &origin, &delta);
    CHECK(a);
    values = DXGetArrayData(a);
    CHECK(values && values[0] == 127 && values[1] == 0 && values[2] == -127);
    DXDelete((Object)a);

    /* A final result that cannot fit is rejected rather than wrapped. */
    origin = 127; delta = 1;
    CHECK(!DXNewRegularArray(TYPE_BYTE, 1, 2, &origin, &delta));
    CHECK(DXGetError() != ERROR_NONE);
    DXResetError();
    origin = -128; delta = -1;
    CHECK(!DXNewRegularArray(TYPE_BYTE, 1, 2, &origin, &delta));
    CHECK(DXGetError() != ERROR_NONE);
    DXResetError();
    unsigned char uorigin = 254, udelta = 1;
    a = (Array)DXNewRegularArray(TYPE_UBYTE, 1, 2, &uorigin, &udelta);
    CHECK(a);
    const unsigned char *uvalues = DXGetArrayData(a);
    CHECK(uvalues && uvalues[0] == 254 && uvalues[1] == 255);
    DXDelete((Object)a);
    CHECK(!DXNewRegularArray(TYPE_UBYTE, 1, 3, &uorigin, &udelta));
    CHECK(DXGetError() != ERROR_NONE);
    DXResetError();

    /* The product has a partial sum of 200, but its final result fits. */
    signed char terms_data[] = {100, 100, -90};
    Array terms[3];
    for (int i = 0; i < 3; ++i) {
        terms[i] = DXNewArray(TYPE_BYTE, CATEGORY_REAL, 0);
        CHECK(terms[i] && DXAddArrayData(terms[i], 0, 1, &terms_data[i]));
    }
    a = (Array)DXNewProductArrayV(3, terms);
    CHECK(a);
    h = DXCreateArrayHandle(a);
    CHECK(h);
    entry = DXCalculateArrayEntry(h, 0, &scratch);
    CHECK(entry && *entry == 110);
    CHECK(DXFreeArrayHandle(h));
    values = DXGetArrayData(a);
    CHECK(values && values[0] == 110);
    DXDelete((Object)a);

    /* This product has a final sum of 200. Both read paths must fail. */
    for (int i = 0; i < 2; ++i) {
        terms[i] = DXNewArray(TYPE_BYTE, CATEGORY_REAL, 0);
        CHECK(terms[i] && DXAddArrayData(terms[i], 0, 1, &terms_data[i]));
    }
    a = (Array)DXNewProductArrayV(2, terms);
    CHECK(a);
    h = DXCreateArrayHandle(a);
    CHECK(h && !DXCalculateArrayEntry(h, 0, &scratch));
    CHECK(DXGetError() != ERROR_NONE);
    DXResetError();
    CHECK(DXFreeArrayHandle(h));
    CHECK(!DXGetArrayData(a) && DXGetError() != ERROR_NONE);
    DXResetError();
    DXDelete((Object)a);

    /* Unsigned products must return 255 exactly and reject 256 in both paths. */
    for (int last = 155; last <= 156; ++last) {
        unsigned char addends[] = {100, (unsigned char)last};
        unsigned char uscratch;
        for (int i = 0; i < 2; ++i) {
            terms[i] = DXNewArray(TYPE_UBYTE, CATEGORY_REAL, 0);
            CHECK(terms[i] && DXAddArrayData(terms[i], 0, 1, &addends[i]));
        }
        a = (Array)DXNewProductArrayV(2, terms);
        CHECK(a);
        h = DXCreateArrayHandle(a);
        CHECK(h);
        const unsigned char *uentry = DXCalculateArrayEntry(h, 0, &uscratch);
        if (last == 155) {
            CHECK(uentry && *uentry == 255);
        } else {
            CHECK(!uentry && DXGetError() != ERROR_NONE);
            DXResetError();
        }
        CHECK(DXFreeArrayHandle(h));
        uvalues = DXGetArrayData(a);
        if (last == 155) {
            CHECK(uvalues && uvalues[0] == 255);
        } else {
            CHECK(!uvalues && DXGetError() != ERROR_NONE);
            DXResetError();
        }
        CHECK(DXDelete((Object)a));
    }
}

static void grid_arrays(void)
{
    int shape[] = {3, 4};
    float origin[] = {2, -1}, delta[] = {2, 0, 0, 3};
    Array positions = DXMakeGridPositionsV(2, shape, origin, delta);
    Array connections = DXMakeGridConnectionsV(2, shape);
    CHECK(positions && connections);
    CHECK(DXGetArrayClass(positions) == CLASS_PRODUCTARRAY);
    CHECK(DXGetArrayClass(connections) == CLASS_MESHARRAY);
    int dimensions, counts[2];
    float actual_origin[2], actual_delta[4];
    CHECK(DXQueryGridPositions(positions, &dimensions, counts, actual_origin, actual_delta));
    CHECK(dimensions == 2 && counts[0] == 3 && counts[1] == 4);
    CHECK(memcmp(origin, actual_origin, sizeof(origin)) == 0);
    CHECK(memcmp(delta, actual_delta, sizeof(delta)) == 0);
    CHECK(DXQueryGridConnections(connections, &dimensions, counts));
    CHECK(dimensions == 2 && counts[0] == 3 && counts[1] == 4);
    CHECK(DXGetProductArrayInfo((ProductArray)positions, &dimensions, NULL) && dimensions == 2);
    CHECK(DXGetMeshArrayInfo((MeshArray)connections, &dimensions, NULL) && dimensions == 2);
    int offsets[] = {2, 5};
    CHECK(DXSetMeshOffsets((MeshArray)connections, offsets));
    CHECK(DXGetMeshOffsets((MeshArray)connections, counts));
    CHECK(counts[0] == offsets[0] && counts[1] == offsets[1]);

    ArrayHandle ph = DXCreateArrayHandle(positions);
    ArrayHandle ch = DXCreateArrayHandle(connections);
    float coordinate[2];
    int quad[4];
    CHECK(ph && ch);
    float *point = DXCalculateArrayEntry(ph, 6, coordinate);
    CHECK(point && point[0] == 4 && point[1] == 5);
    int *cell = DXCalculateArrayEntry(ch, 4, quad);
    CHECK(cell && cell[0] == 5 && cell[1] == 6 && cell[2] == 9 && cell[3] == 10);
    CHECK(DXFreeArrayHandle(ph) && DXFreeArrayHandle(ch));
    CHECK(DXDelete((Object)positions) && DXDelete((Object)connections));
}

static void attributes_and_copies(void)
{
    Object value = (Object)DXNewGroup();
    CHECK(value);
    CHECK(DXSetIntegerAttribute(value, "index", 7));
    CHECK(DXSetFloatAttribute(value, "scale", 2.5));
    CHECK(DXSetStringAttribute(value, "units", "km"));
    CHECK(DXSetObjectTag(value, -101));
    CHECK(DXGetObjectTag(value) == -101);

    Object copy = DXCopy(value, COPY_STRUCTURE);
    CHECK(copy && copy != value && DXCopyAttributes(copy, value));
    int index;
    float scale;
    char *units;
    CHECK(DXGetIntegerAttribute(copy, "index", &index) && index == 7);
    CHECK(DXGetFloatAttribute(copy, "scale", &scale) && scale == 2.5);
    CHECK(DXGetStringAttribute(copy, "units", &units) && strcmp(units, "km") == 0);
    CHECK(DXDeleteAttribute(copy, "units"));
    CHECK(DXGetAttribute(copy, "units") == NULL && DXGetAttribute(value, "units"));
    CHECK(DXDelete(copy) && DXDelete(value));
}

static void component_storage_contracts(void)
{
    for (int dim = 1; dim <= 4; ++dim) {
        float values[] = {1, 2, 3, 4, 5, 6, 7, 8};
        Array a = DXNewArray(TYPE_FLOAT, CATEGORY_REAL, 1, dim);
        CHECK(a && DXAddArrayData(a, 0, 2, values));
        Pointer data = NULL;
        int count = 0;
        CHECK(DXComponentReq(a, &data, &count, 0, TYPE_FLOAT, dim));
        CHECK(count == 2 && data == DXGetArrayData(a));
        CHECK(DXComponentReqLoc(a, &data, NULL, 2, TYPE_FLOAT, dim));
        CHECK(data && !memcmp(data, values, 2 * dim * sizeof(float)));
        CHECK(DXFreeArrayDataLocal(a, data));
        CHECK(DXComponentOptLoc(a, &data, &count, 0, TYPE_FLOAT, dim));
        CHECK(count == 2 && ((float *)data)[dim] == values[dim]);
        CHECK(DXFreeArrayDataLocal(a, data));
        CHECK(!DXComponentReq(a, NULL, NULL, 3, TYPE_FLOAT, dim));
        CHECK(DXGetError() != ERROR_NONE);
        DXResetError();
        CHECK(DXDelete((Object)a));
    }
    CHECK(DXComponentOptLoc(NULL, NULL, NULL, 0, TYPE_FLOAT, 3));
    CHECK(!DXComponentReq(NULL, NULL, NULL, 0, TYPE_FLOAT, 3));
    DXResetError();
}

static void group_and_series(void)
{
    Group group = DXNewGroup();
    Series series = DXNewSeries();
    Object a = (Object)DXMakeInteger(7);
    Object b = (Object)DXMakeInteger(9);
    CHECK(group && series && a && b);
    CHECK(DXSetMember(group, "low", a));
    CHECK(DXSetMember(group, "high", b));
    CHECK(DXSetGroupType(group, TYPE_INT, CATEGORY_REAL, 0));
    Type type;
    CHECK(DXGetType((Object)group, &type, NULL, NULL, NULL) && type == TYPE_INT);
    CHECK(DXUnsetGroupType(group));
    char *name;
    int count;
    CHECK(DXGetMemberCount(group, &count) && count == 2);
    CHECK(DXGetEnumeratedMember(group, 1, &name) == b && strcmp(name, "high") == 0);
    CHECK(DXGetMember(group, "low") == a);
    CHECK(DXSetSeriesMember(series, 0, 0.25, a));
    CHECK(DXSetSeriesMember(series, 1, 0.75, b));
    float position;
    CHECK(DXGetSeriesMember(series, 1, &position) == b && position == 0.75);
    CHECK(DXGetGroupClass((Group)series) == CLASS_SERIES);
    CHECK(DXDelete((Object)group) && DXDelete((Object)series));
}

static void array_conversion(void)
{
    char *names[] = {"north", "south-east"};
    Array strings = DXMakeStringListV(2, names);
    char *name;
    CHECK(strings && DXExtractNthString((Object)strings, 1, &name));
    CHECK(strcmp(name, names[1]) == 0);

    int input[] = {-2, 6, 9};
    Array a = DXNewArray(TYPE_INT, CATEGORY_REAL, 0);
    CHECK(a && DXAddArrayData(a, 0, 3, input));
    CHECK(DXQueryArrayConvert(a, TYPE_DOUBLE, CATEGORY_REAL, 0));
    Array converted = DXArrayConvert(a, TYPE_DOUBLE, CATEGORY_REAL, 0);
    CHECK(converted && DXTypeCheck(converted, TYPE_DOUBLE, CATEGORY_REAL, 0));
    double *values = DXGetArrayData(converted);
    CHECK(values && values[0] == -2 && values[1] == 6 && values[2] == 9);
    int count;
    float floats[3];
    CHECK(DXQueryParameter((Object)a, TYPE_FLOAT, 1, &count) && count == 3);
    CHECK(DXExtractParameter((Object)a, TYPE_FLOAT, 1, count, floats));
    CHECK(floats[0] == -2 && floats[1] == 6 && floats[2] == 9);
    CHECK(DXDelete((Object)strings) && DXDelete((Object)a) && DXDelete((Object)converted));
}

static void conditional_cull(void)
{
    Field field = DXNewField();
    Point points[] = {{1, 2, 3}, {4, 5, 6}, {7, 8, 9}};
    Array positions = DXNewArray(TYPE_FLOAT, CATEGORY_REAL, 1, 3);
    CHECK(field && positions && DXAddArrayData(positions, 0, 3, points));
    CHECK(DXSetComponentValue(field, "positions", (Object)positions));
    CHECK(DXEndField(field));
    InvalidComponentHandle handle =
        DXCreateInvalidComponentHandle((Object)field, NULL, "positions");
    CHECK(handle && DXSetElementInvalid(handle, 1));
    CHECK(DXSaveInvalidComponent(field, handle));
    DXFreeInvalidComponentHandle(handle);

    Object result = DXCullConditional((Object)field);
    CHECK(result && DXGetObjectClass(result) == CLASS_FIELD);
    Array kept = (Array)DXGetComponentValue((Field)result, "positions");
    int count;
    CHECK(kept && DXGetArrayInfo(kept, &count, NULL, NULL, NULL, NULL));
    CHECK(count == 2);
    Point *data = DXGetArrayData(kept);
    CHECK(data);
    check_point(data[0], points[0]);
    check_point(data[1], points[2]);
    CHECK(DXDelete(result));
}

static void invalid_elements(void)
{
    Array a = DXNewArray(TYPE_INT, CATEGORY_REAL, 0);
    CHECK(a && DXAddArrayData(a, 0, 8, NULL));
    InvalidComponentHandle handle = DXCreateInvalidComponentHandle((Object)a, NULL, "positions");
    CHECK(handle && DXGetValidCount(handle) == 8);
    CHECK(DXSetElementInvalid(handle, 2) && DXSetElementInvalid(handle, 6));
    CHECK(DXGetInvalidCount(handle) == 2 && DXGetValidCount(handle) == 6);
    CHECK(DXIsElementInvalid(handle, 2) && DXIsElementValid(handle, 3));
    CHECK(DXInitGetNextInvalidElementIndex(handle));
    CHECK(DXGetNextInvalidElementIndex(handle) == 2);
    CHECK(DXGetNextInvalidElementIndex(handle) == 6);
    CHECK(DXGetNextInvalidElementIndex(handle) == -1);
    CHECK(DXInvertValidity(handle));
    CHECK(DXInitGetNextValidElementIndex(handle));
    CHECK(DXGetNextValidElementIndex(handle) == 2);
    CHECK(DXGetNextValidElementIndex(handle) == 6);
    CHECK(DXGetNextValidElementIndex(handle) == -1);
    CHECK(DXFreeInvalidComponentHandle(handle));

    handle = DXCreateInvalidComponentHandle((Object)a, NULL, "positions");
    CHECK(handle && DXSetAllValid(handle) && DXGetValidCount(handle) == 8);
    CHECK(DXSetAllInvalid(handle) && DXGetInvalidCount(handle) == 8);
    CHECK(DXSetElementValid(handle, 4) && DXGetValidCount(handle) == 1);
    CHECK(DXIsElementValidSequential(handle, 4));
    CHECK(DXIsElementInvalidSequential(handle, 5));
    CHECK(DXFreeInvalidComponentHandle(handle));
    CHECK(DXDelete((Object)a));
}

struct sample {
    int id;
    int value;
};

static PseudoKey sample_hash(Key key)
{
    return ((struct sample *)key)->id;
}

static int compare_samples(Key key, Element element)
{
    return ((struct sample *)key)->id != ((struct sample *)element)->id;
}

static void hash_table_updates(void)
{
    HashTable table = DXCreateHash(sizeof(struct sample), sample_hash, compare_samples);
    CHECK(table);
    for (int i = 0; i < 128; ++i) {
        struct sample entry = {i, i * 2};
        CHECK(DXInsertHashElement(table, &entry));
    }
    struct sample update = {31, 999};
    CHECK(DXInsertHashElement(table, &update));
    struct sample removed = {62, 0};
    CHECK(DXDeleteHashElement(table, &removed));
    for (int i = 0; i < 128; ++i) {
        struct sample key = {i, 0};
        struct sample *value = DXQueryHashElement(table, &key);
        if (i == removed.id)
            CHECK(value == NULL);
        else
            CHECK(value && value->id == i && value->value == (i == 31 ? 999 : i * 2));
    }

    CHECK(DXInitGetNextHashElement(table));
    int seen[128] = {0};
    struct sample *entry;
    while ((entry = DXGetNextHashElement(table)) != NULL) {
        CHECK(entry->id >= 0 && entry->id < 128);
        CHECK(!seen[entry->id]);
        seen[entry->id] = 1;
    }
    for (int i = 0; i < 128; ++i)
        CHECK(seen[i] == (i != removed.id));
    CHECK(DXDestroyHash(table));
}

static void segmented_list(void)
{
    SegList *list = DXNewSegList(sizeof(int), 1, 2);
    CHECK(list);
    for (int i = 0; i < 5; ++i) {
        int *item = DXNewSegListItem(list);
        CHECK(item);
        *item = 10 + i;
    }
    SegListSegment *last = DXNewSegListSegment(list, 2);
    CHECK(last);
    int *tail = DXGetSegListSegmentPointer(last);
    CHECK(tail);
    tail[0] = 15;
    tail[1] = 16;
    CHECK(DXGetSegListItemCount(list) == 7);
    CHECK(DXInitGetNextSegListItem(list));
    for (int i = 0; i < 7; ++i) {
        int *item = DXGetNextSegListItem(list);
        CHECK(item && *item == 10 + i);
    }
    CHECK(!DXGetNextSegListItem(list));

    CHECK(DXInitGetNextSegListSegment(list));
    SegListSegment *segment;
    int seen = 0;
    while ((segment = DXGetNextSegListSegment(list)) != NULL)
        seen += DXGetSegListSegmentItemCount(segment);
    CHECK(seen == 7);
    CHECK(DXDeleteSegList(list));
}

static void cameras_and_lights(void)
{
    Camera c = DXNewCamera();
    Point from, to;
    Vector up;
    CHECK(c && DXSetView(c, DXPt(0, 0, 8), DXPt(0, 0, 0), DXVec(0, 1, 0)));
    CHECK(DXGetView(c, &from, &to, &up));
    check_point(from, DXPt(0, 0, 8));
    check_point(to, DXPt(0, 0, 0));
    check_point(up, DXVec(0, 1, 0));
    CHECK(DXSetOrthographic(c, 4, 0.5) && DXSetResolution(c, 80, 1));
    int w, h;
    CHECK(DXGetCameraResolution(c, &w, &h) && w == 80 && h == 40);
    float width, aspect;
    CHECK(DXGetOrthographic(c, &width, &aspect) && width == 4 && aspect == 0.5);
    CHECK(DXSetPerspective(c, 1, 0.75));
    CHECK(DXGetPerspective(c, &width, &aspect) && width == 1 && aspect == 0.75);
    RGBColor color = DXRGB(0.25, 0.5, 0.75);
    RGBColor actual;
    CHECK(DXSetBackgroundColor(c, color) && DXGetBackgroundColor(c, &actual));
    CHECK(actual.r == color.r && actual.g == color.g && actual.b == color.b);
    CHECK(DXDelete((Object)c));

    Light ambient = DXNewAmbientLight(color);
    Light distant = DXNewCameraDistantLight(DXVec(0, 0, 1), color);
    CHECK(ambient && distant && DXQueryAmbientLight(ambient, &actual));
    CHECK(actual.r == color.r && actual.g == color.g && actual.b == color.b);
    CHECK(DXQueryCameraDistantLight(distant, &up, &actual));
    check_point(up, DXVec(0, 0, 1));
    CHECK(actual.r == color.r && actual.g == color.g && actual.b == color.b);
    CHECK(DXDelete((Object)ambient) && DXDelete((Object)distant));
}

static void wrappers(void)
{
    Object value = (Object)DXMakeInteger(7);
    Object other = (Object)DXMakeInteger(8);
    Matrix translate = DXTranslate(DXVec(1, 2, 3));
    CHECK(value && other && DXReference(value) && DXReference(other));
    Xform transformed = DXNewXform(value, translate);
    Screen screen = DXNewScreen(value, SCREEN_VIEWPORT, 1);
    Clipped clipped = DXNewClipped(value, other);
    CHECK(value && other && transformed && screen && clipped);

    Object child, clip;
    Matrix matrix;
    int position, z;
    CHECK(DXGetXformInfo(transformed, &child, &matrix) && child == value);
    check_point(DXApply(DXPt(0, 0, 0), matrix), DXPt(1, 2, 3));
    CHECK(DXSetXformMatrix(transformed, DXScale(2, 2, 2)));
    CHECK(DXSetXformObject(transformed, other));
    CHECK(DXGetXformInfo(transformed, &child, &matrix) && child == other);
    check_point(DXApply(DXPt(1, 2, 3), matrix), DXPt(2, 4, 6));
    CHECK(DXGetScreenInfo(screen, &child, &position, &z) && child == value);
    CHECK(position == SCREEN_VIEWPORT && z == 1);
    CHECK(DXSetScreenObject(screen, other));
    CHECK(DXGetScreenInfo(screen, &child, NULL, NULL) && child == other);
    CHECK(DXGetClippedInfo(clipped, &child, &clip) && child == value && clip == other);
    CHECK(DXSetClippedObjects(clipped, other, value));
    CHECK(DXGetClippedInfo(clipped, &child, &clip) && child == other && clip == value);
    CHECK(DXDelete((Object)transformed) && DXDelete((Object)screen) && DXDelete((Object)clipped));
    CHECK(DXDelete(value) && DXDelete(other));
}

static void check_scalar_statistics(Array a, float lo, float hi)
{
    float minimum, maximum, average, deviation;
    CHECK(DXStatistics((Object)a, "data", &minimum, &maximum, &average, &deviation));
    CHECK(fabs(minimum - lo) < 1e-5 && fabs(maximum - hi) < 1e-5);
    CHECK(fabs(average - (lo + hi) / 2) < 1e-5);
    CHECK(fabs(deviation - (hi - lo) / sqrt(2.0)) < 1e-5);

    Array scalars = DXScalarConvert(a);
    CHECK(scalars && DXTypeCheck(scalars, TYPE_FLOAT, CATEGORY_REAL, 0));
    float *values = DXGetArrayData(scalars);
    CHECK(values && fabs(values[0] - lo) < 1e-5 && fabs(values[1] - hi) < 1e-5);
    if (scalars != a)
        CHECK(DXDelete((Object)scalars));
}

/* Populate each representation directly, so the statistics tests exercise
 * the requested storage type regardless of the public conversion rules. */
static Array typed_array(Type type, int rank, int *shape, const int *input, int width)
{
    Array a = DXNewArrayV(type, CATEGORY_REAL, rank, shape);
    CHECK(a && DXAddArrayData(a, 0, 2, NULL));
    void *data = DXGetArrayData(a);
    CHECK(data);

#define STORE_VALUES(c_type)                                 \
    do {                                                     \
        c_type *values = data;                               \
        for (int i = 0; i < 2 * width; ++i)                   \
            values[i] = (c_type)input[i];                    \
    } while (0)
    switch (type) {
    case TYPE_BYTE:   STORE_VALUES(signed char); break;
    case TYPE_UBYTE:  STORE_VALUES(unsigned char); break;
    case TYPE_SHORT:  STORE_VALUES(short); break;
    case TYPE_USHORT: STORE_VALUES(unsigned short); break;
    case TYPE_INT:    STORE_VALUES(int); break;
    case TYPE_UINT:   STORE_VALUES(unsigned int); break;
    case TYPE_FLOAT:  STORE_VALUES(float); break;
    case TYPE_DOUBLE: STORE_VALUES(double); break;
    default:         CHECK(0);
    }
#undef STORE_VALUES
    return a;
}

static void statistics_by_type_and_shape(void)
{
    static const Type types[] = {
        TYPE_BYTE, TYPE_UBYTE, TYPE_SHORT, TYPE_USHORT,
        TYPE_INT, TYPE_UINT, TYPE_FLOAT, TYPE_DOUBLE
    };
    for (int rank = 1; rank <= 2; ++rank) {
        for (int dimension = 2; dimension <= 4; ++dimension) {
            int shape[] = {dimension, dimension};
            int data[2 * 4 * 4] = {0};
            float lo, hi;
            if (rank == 1) {
                /* Two vectors with Euclidean norms 5 and 6. */
                data[0] = 3;
                data[1] = 4;
                data[dimension + 1] = 6;
                lo = 5;
                hi = 6;
            } else {
                /* Upper triangular matrices with determinants 2^n and 3^n. */
                lo = hi = 1;
                for (int i = 0; i < dimension; ++i) {
                    data[i * (dimension + 1)] = 2;
                    data[dimension * dimension + i * (dimension + 1)] = 3;
                    lo *= 2;
                    hi *= 3;
                }
                data[1] = 1;
                data[dimension * dimension + 1] = 4;
            }

            int width = rank == 1 ? dimension : dimension * dimension;
            for (size_t i = 0; i < sizeof(types) / sizeof(types[0]); ++i) {
                Array a = typed_array(types[i], rank, shape, data, width);
                check_scalar_statistics(a, lo, hi);
                CHECK(DXDelete((Object)a));
            }
        }
    }
}

static void widening_conversions(void)
{
    static const struct {
        Type input;
        int first, last;
        Type output[7];
        size_t count;
    } cases[] = {
        {TYPE_BYTE, -127, 119, {TYPE_SHORT, TYPE_INT, TYPE_FLOAT, TYPE_DOUBLE}, 4},
        {TYPE_UBYTE, 128, 253, {TYPE_SHORT, TYPE_USHORT, TYPE_INT, TYPE_UINT, TYPE_FLOAT, TYPE_DOUBLE}, 6},
        {TYPE_SHORT, -32001, 21023, {TYPE_INT, TYPE_FLOAT, TYPE_DOUBLE}, 3},
        {TYPE_USHORT, 33000, 65000, {TYPE_INT, TYPE_UINT, TYPE_FLOAT, TYPE_DOUBLE}, 4},
        {TYPE_INT, -100000, 100001, {TYPE_DOUBLE}, 1},
        {TYPE_UINT, 100000, 200001, {TYPE_FLOAT, TYPE_DOUBLE}, 2},
        {TYPE_FLOAT, -200001, 123456, {TYPE_DOUBLE}, 1},
    };

    for (size_t i = 0; i < sizeof(cases) / sizeof(cases[0]); ++i) {
        int data[] = {cases[i].first, cases[i].last};
        Array a = typed_array(cases[i].input, 0, NULL, data, 1);
        for (size_t j = 0; j < cases[i].count; ++j) {
            Type output = cases[i].output[j];
            CHECK(DXQueryArrayConvertV(a, output, CATEGORY_REAL, 0, NULL));
            Array b = DXArrayConvertV(a, output, CATEGORY_REAL, 0, NULL);
            CHECK(b && DXTypeCheck(b, output, CATEGORY_REAL, 0));
            Array scalars = DXScalarConvert(b);
            CHECK(scalars);
            float *values = DXGetArrayData(scalars);
            CHECK(values && values[0] == data[0] && values[1] == data[1]);
            if (scalars != b)
                CHECK(DXDelete((Object)scalars));
            CHECK(DXDelete((Object)b));
        }
        CHECK(DXDelete((Object)a));
    }
}

static void runtime_interfaces(void)
{
    int version = -1;
    char *label = "";
    CHECK(DXVersionString(&label) && label && *label);
    CHECK(DXSymbolInterface(&version) && version == DXD_SYMBOL_INTERFACE_VERSION);
    version = -1;
    CHECK(DXOutboardInterface(&version) && version == DXD_OUTBOARD_INTERFACE_VERSION);
    version = -1;
    CHECK(DXHwddInterface(&version) && version == DXD_HWDD_INTERFACE_VERSION);

    double start = DXGetTime();
    DXWaitTime(0.001);
    CHECK(isfinite(start) && DXGetTime() >= start);
}

static void cache_lifecycle(void)
{
    char key[] = "libdx-api-cache-test";
    Object input = (Object)DXMakeInteger(3);
    Object input_args[] = {input};
    Object value = (Object)DXMakeFloat(2.5f);
    CHECK(input && value);
    CHECK(DXSetCacheEntryV(value, CACHE_PERMANENT, key, 0, 1, input_args));
    Object found = DXGetCacheEntry(key, 0, 1, input);
    float actual;
    CHECK(found && DXExtractFloat(found, &actual) && actual == 2.5);
    CHECK(!DXGetCacheEntryV(key, 1, 1, input_args));
    CHECK(DXSetCacheEntry(NULL, 0.0, key, 0, 1, input));
    CHECK(!DXGetCacheEntryV(key, 0, 1, input_args));
    CHECK(DXExtractFloat(found, &actual) && actual == 2.5);
    CHECK(DXDelete(found) && DXDelete(input));
}

struct task_args {
    int *destination;
    int value;
};

static Error write_task_value(Pointer context)
{
    struct task_args *args = context;
    *args->destination = args->value;
    return OK;
}

static void task_arguments_and_abort(void)
{
    int results[3] = {0};
    CHECK(DXCreateTaskGroup());
    struct task_args args;
    for (int i = 0; i < 3; ++i) {
        args.destination = &results[i];
        args.value = (i + 1) * 5;
        CHECK(DXAddTask(write_task_value, &args, sizeof(args), i + 1));
    }
    CHECK(DXExecuteTaskGroup());
    CHECK(results[0] == 5 && results[1] == 10 && results[2] == 15);
    args.value = 99;
    CHECK(DXCreateTaskGroup());
    CHECK(DXAddTask(write_task_value, &args, sizeof(args), 1));
    CHECK(DXAbortTaskGroup());
    CHECK(results[2] == 15);
}

static void field_geometry_and_mutation(void)
{
    Field f = DXNewField();
    CHECK(f);
    Point points[] = {{0, 0, 0}, {2, 0, 0}, {0, 3, 0}, {2, 3, 0}};
    int triangles[] = {0, 1, 2, 1, 3, 2};
    Array positions = DXNewArray(TYPE_FLOAT, CATEGORY_REAL, 1, 3);
    Array connections = DXNewArray(TYPE_INT, CATEGORY_REAL, 1, 3);
    CHECK(positions && DXAddArrayData(positions, 0, 4, points));
    CHECK(connections && DXAddArrayData(connections, 0, 2, triangles));
    CHECK(DXSetComponentValue(f, "positions", (Object)positions));
    CHECK(DXSetConnections(f, "triangles", connections));
    CHECK(DXEndField(f));

    Array conn = DXGetConnections(f, "triangles");
    CHECK(conn && DXTypeCheck(conn, TYPE_INT, CATEGORY_REAL, 1, 3));
    Array neighbors = DXNeighbors(f);
    CHECK(neighbors);
    int *indices = DXGetArrayData(neighbors);
    CHECK(indices);
    int adjacent = 0, boundary = 0;
    for (int i = 0; i < 6; ++i) {
        adjacent += indices[i] == 1 - i / 3;
        boundary += indices[i] == -1;
    }
    CHECK(adjacent == 2 && boundary == 4);

    Object metadata = (Object)DXMakeInteger(9);
    CHECK(metadata && DXSetComponentValue(f, "sample", metadata));
    CHECK(DXSetComponentAttribute(f, "sample", "units", (Object)DXNewString("K")));
    char *units;
    CHECK(DXExtractString(DXGetComponentAttribute(f, "sample", "units"), &units));
    CHECK(strcmp(units, "K") == 0);
    CHECK(DXRename((Object)f, "sample", "temperature"));
    CHECK(!DXExists((Object)f, "sample"));
    CHECK(DXGetComponentValue(f, "temperature") == metadata);
    CHECK(DXRemove((Object)f, "temperature"));
    CHECK(!DXGetComponentValue(f, "temperature"));
    CHECK(DXDelete((Object)f));
}

static void images_and_rgb_output(void)
{
    Field image = DXMakeImage(3, 1);
    CHECK(image);
    int x, y, width, height;
    CHECK(DXGetImageBounds((Object)image, &x, &y, &width, &height));
    CHECK(x == 0 && y == 0 && width == 3 && height == 1);

    RGBColor *pixels = DXGetPixels(image);
    CHECK(pixels);
    pixels[0] = DXRGB(1, 0, 0);
    pixels[1] = DXRGB(0, 1, 0);
    pixels[2] = DXRGB(0, 0, 1);

    FILE *rgb = tmpfile();
    CHECK(rgb && DXOutputRGB(image, fileno(rgb)));
    CHECK(fseek(rgb, 0, SEEK_SET) == 0);
    unsigned char expected[] = {255, 0, 0, 0, 255, 0, 0, 0, 255};
    unsigned char actual[sizeof(expected)];
    CHECK(fread(actual, 1, sizeof(actual), rgb) == sizeof(actual));
    CHECK(memcmp(actual, expected, sizeof(actual)) == 0);
    CHECK(fgetc(rgb) == EOF && !ferror(rgb));
    CHECK(fclose(rgb) == 0);
    CHECK(DXDelete((Object)image));
}

static void call_module(void)
{
    ModuleInput inputs[3];
    ModuleOutput outputs[1];
    Object sum = NULL;
    CHECK(DXModSetStringInput(&inputs[0], "expression", "$0+$1"));
    CHECK(DXModSetIntegerInput(&inputs[1], "input", 5));
    CHECK(DXModSetFloatInput(&inputs[2], "input1", 1.25));
    DXModSetObjectOutput(&outputs[0], "output", &sum);
    CHECK(DXCallModule("Compute", 3, inputs, 1, outputs));
    float actual;
    CHECK(DXExtractFloat(sum, &actual) && actual == 6.25);
    CHECK(DXDelete(sum));
}

/*
 * Affine data are reproduced exactly by multilinear interpolation. Use both
 * ascending and descending axes and keep the outside point between valid
 * samples to check where DXInterpolate stops writing.
 */
static void interpolation_on_regular_grids(void)
{
    const enum interp_init modes[] = {
        INTERP_INIT_DELAY, INTERP_INIT_IMMEDIATE, INTERP_INIT_PARALLEL,
    };
    int counts[] = {2, 2, 2};
    float origin[] = {0, 0, 0};

    for (int dimension = 1; dimension <= 3; ++dimension) {
        for (int sign = -1; sign <= 1; sign += 2) {
            float deltas[9] = {0};
            float samples[12] = {0};
            float data[8];
            int corners = 1 << dimension;

            for (int axis = 0; axis < dimension; ++axis) {
                deltas[axis * dimension + axis] = (float)sign;
                samples[axis] = sign * .25f;
                samples[dimension + axis] = sign * .75f;
                samples[2 * dimension + axis] = sign * 2.0f;
                samples[3 * dimension + axis] = sign * .5f;
            }
            for (int corner = 0; corner < corners; ++corner) {
                data[corner] = 5;
                for (int axis = 0; axis < dimension; ++axis) {
                    if (corner & (1 << (dimension - axis - 1)))
                        data[corner] += (float)(axis + 1);
                }
            }

            Field field = DXNewField();
            Array positions = DXMakeGridPositionsV(dimension, counts, origin, deltas);
            Array connections = DXMakeGridConnectionsV(dimension, counts);
            Array values = DXNewArray(TYPE_FLOAT, CATEGORY_REAL, 0);
            CHECK(field && positions && connections && values);
            CHECK(DXAddArrayData(values, 0, corners, data));
            CHECK(DXSetStringAttribute((Object)values, "dep", "positions"));
            CHECK(DXSetComponentValue(field, "positions", (Object)positions));
            CHECK(DXSetComponentValue(field, "connections", (Object)connections));
            CHECK(DXSetComponentValue(field, "data", (Object)values));
            CHECK(DXEndField(field));
            CHECK(DXReference((Object)field));

            float scale = dimension * (dimension + 1) / 2.0f;
            for (size_t i = 0; i < sizeof(modes) / sizeof(modes[0]); ++i) {
                Interpolator interp = DXNewInterpolator((Object)field, modes[i], 0);
                CHECK(interp);

                int remaining = 4;
                float result[] = {-1, -1, -1, -1};
                CHECK(DXInterpolate(interp, &remaining, samples, result));
                CHECK(remaining == 2);
                CHECK(fabsf(result[0] - (5 + .25f * scale)) < 1e-5f);
                CHECK(fabsf(result[1] - (5 + .75f * scale)) < 1e-5f);
                CHECK(result[2] == -1 && result[3] == -1);

                remaining = 1;
                CHECK(DXInterpolate(interp, &remaining, samples + 3 * dimension, result));
                CHECK(remaining == 0);
                CHECK(fabsf(result[0] - (5 + .5f * scale)) < 1e-5f);

                if (modes[i] != INTERP_INIT_DELAY) {
                    Interpolator copy = (Interpolator)DXCopy((Object)interp, COPY_STRUCTURE);
                    CHECK(copy && copy != interp);
                    remaining = 2;
                    CHECK(DXInterpolate(copy, &remaining, samples, result));
                    CHECK(remaining == 0);
                    CHECK(fabsf(result[1] - (5 + .75f * scale)) < 1e-5f);
                    CHECK(DXDelete((Object)copy));
                }
                CHECK(DXDelete((Object)interp));
            }
            CHECK(DXDelete((Object)field));
        }
    }
}

static void product_and_mesh_layouts(void)
{
    float origin1 = 1, origin2 = 10, delta1 = 2, delta2 = 4;
    Array x = (Array)DXNewRegularArray(TYPE_FLOAT, 1, 3, &origin1, &delta1);
    Array y = (Array)DXNewRegularArray(TYPE_FLOAT, 1, 2, &origin2, &delta2);
    CHECK(x && y);
    ProductArray product = DXNewProductArray(2, x, y);
    CHECK(product);

    Array terms[2];
    int count;
    CHECK(DXGetProductArrayInfo(product, &count, terms) == product);
    CHECK(count == 2 && terms[0] == x && terms[1] == y);
    CHECK(DXGetArrayInfo((Array)product, &count, NULL, NULL, NULL, NULL) && count == 6);

    ArrayHandle handle = DXCreateArrayHandle((Array)product);
    CHECK(handle);
    const float expected[] = {11, 15, 13, 17, 15, 19};
    for (int i = 0; i < 6; ++i) {
        float scratch;
        float *value = DXCalculateArrayEntry(handle, i, &scratch);
        CHECK(value && *value == expected[i]);
    }
    CHECK(DXFreeArrayHandle(handle));
    CHECK(DXDelete((Object)product));

    Array row = (Array)DXNewPathArray(3);
    Array column = (Array)DXNewPathArray(4);
    CHECK(row && column);
    MeshArray mesh = DXNewMeshArray(2, row, column);
    CHECK(mesh);
    CHECK(DXGetMeshArrayInfo(mesh, &count, terms) == mesh);
    CHECK(count == 2 && terms[0] == row && terms[1] == column);
    int offsets[] = {5, 9};
    int got[2];
    CHECK(DXSetMeshOffsets(mesh, offsets) == mesh);
    CHECK(DXGetMeshOffsets(mesh, got) == mesh && got[0] == 5 && got[1] == 9);
    handle = DXCreateArrayHandle((Array)mesh);
    CHECK(handle);
    for (int i = 0; i < 6; ++i) {
        int scratch[4];
        int start = 4 * (i / 3) + i % 3;
        int *value = DXCalculateArrayEntry(handle, i, scratch);
        CHECK(value && value[0] == start && value[1] == start + 1);
        CHECK(value[2] == start + 4 && value[3] == start + 5);
    }
    CHECK(DXFreeArrayHandle(handle));
    CHECK(DXDelete((Object)mesh));
}

static Field label_part(Field input, char *args, int size)
{
    if (size != sizeof(int)) {
        DXSetError(ERROR_INTERNAL, "unexpected test argument size");
        return NULL;
    }

    int label;
    memcpy(&label, args, sizeof(label));
    Field copy = (Field)DXCopy((Object)input, COPY_STRUCTURE);
    if (!copy)
        return NULL;
    if (!DXSetIntegerAttribute((Object)copy, "label", label)) {
        DXDelete((Object)copy);
        return NULL;
    }
    return copy;
}

static void nested_part_processing(void)
{
    Field first = DXNewField();
    Field second = DXNewField();
    Field replacement = DXNewField();
    Group nested = DXNewGroup();
    Group root = DXNewGroup();
    CHECK(first && second && replacement && nested && root);
    CHECK(DXSetMember(nested, "inner", (Object)second));
    CHECK(DXSetMember(root, "outer", (Object)first));
    CHECK(DXSetMember(root, "nested", (Object)nested));
    CHECK(DXGetPart((Object)root, 0) == first);
    CHECK(DXGetPart((Object)root, 1) == second);
    CHECK(DXGetPartClass((Object)root, 1, CLASS_FIELD) == (Object)second);
    CHECK(!DXGetPart((Object)root, 2));
    CHECK(DXSetPart((Object)root, 1, replacement));
    CHECK(DXGetPart((Object)root, 1) == replacement);

    for (int preserve = 0; preserve <= 1; ++preserve) {
        int label = 7 + preserve;
        Object result = DXProcessParts((Object)root, label_part, &label, sizeof(label), 1, preserve);
        CHECK(result && result != (Object)root);
        for (int i = 0; i < 2; ++i) {
            int actual;
            Field part = DXGetPart(result, i);
            CHECK(part && part != DXGetPart((Object)root, i));
            CHECK(DXGetIntegerAttribute((Object)part, "label", &actual) && actual == label);
            CHECK(!DXGetAttribute((Object)DXGetPart((Object)root, i), "label"));
        }
        CHECK(DXDelete(result));
    }
    CHECK(DXDelete((Object)root));
}

static void string_lists_and_attributes(void)
{
    char *items[] = {"", "humid", "very dry"};
    Array list = DXMakeStringListV(3, items);
    CHECK(list);
    Array other = DXMakeStringList(3, items[0], items[1], items[2]);
    CHECK(other);
    for (int i = 0; i < 3; ++i) {
        char *text = NULL;
        CHECK(DXExtractNthString((Object)list, i, &text));
        CHECK(text && strcmp(text, items[i]) == 0);
        CHECK(DXExtractNthString((Object)other, i, &text));
        CHECK(text && strcmp(text, items[i]) == 0);
    }
    char *text = NULL;
    CHECK(!DXExtractNthString((Object)list, 3, &text));
    CHECK(DXDelete((Object)list) && DXDelete((Object)other));

    String original = DXNewString("Kelvin");
    CHECK(original);
    CHECK(DXSetStringAttribute((Object)original, "unit", "K"));
    String recipient = DXNewString("temperature");
    CHECK(recipient && DXCopyAttributes((Object)recipient, (Object)original));
    CHECK(strcmp(DXGetString(original), "Kelvin") == 0);
    CHECK(strcmp(DXGetString(recipient), "temperature") == 0);
    CHECK(DXGetStringAttribute((Object)recipient, "unit", &text) && strcmp(text, "K") == 0);
    CHECK(DXDeleteAttribute((Object)recipient, "unit"));
    CHECK(!DXGetAttribute((Object)recipient, "unit") && DXGetAttribute((Object)original, "unit"));
    CHECK(DXDelete((Object)recipient) && DXDelete((Object)original));
}

static void interpolation_on_irregular_lines(void)
{
    const enum interp_init modes[] = {
        INTERP_INIT_DELAY, INTERP_INIT_IMMEDIATE, INTERP_INIT_PARALLEL,
    };
    float point_data[] = {0, 1, 3, 6};
    int edge_data[][2] = {{1, 2}, {2, 3}, {0, 1}};
    float vertex_data[] = {4, 6, 10, 16};
    float edge_value = 21;
    float samples[] = {4.5f, 2, .25f, -2};

    for (int per_connection = 0; per_connection <= 1; ++per_connection) {
        Field field = DXNewField();
        Array positions = DXNewArray(TYPE_FLOAT, CATEGORY_REAL, 1, 1);
        Array connections = DXNewArray(TYPE_INT, CATEGORY_REAL, 1, 2);
        Array values = per_connection
            ? (Array)DXNewConstantArray(3, &edge_value, TYPE_FLOAT, CATEGORY_REAL, 0)
            : DXNewArray(TYPE_FLOAT, CATEGORY_REAL, 0);
        CHECK(field && positions && connections && values);
        CHECK(DXAddArrayData(positions, 0, 4, point_data));
        CHECK(DXAddArrayData(connections, 0, 3, edge_data));
        CHECK(DXSetComponentValue(field, "positions", (Object)positions));
        CHECK(DXSetConnections(field, "lines", connections));
        if (per_connection) {
            CHECK(DXSetStringAttribute((Object)values, "dep", "connections"));
        } else {
            CHECK(DXAddArrayData(values, 0, 4, vertex_data));
            CHECK(DXSetStringAttribute((Object)values, "dep", "positions"));
        }
        CHECK(DXSetComponentValue(field, "data", (Object)values));
        CHECK(DXEndField(field));
        CHECK(DXReference((Object)field));

        const float vertex_expected[] = {13, 8, 4.5f};
        const float edge_expected[] = {edge_value, edge_value, edge_value};
        const float *expected = per_connection ? edge_expected : vertex_expected;
        for (size_t i = 0; i < sizeof(modes) / sizeof(modes[0]); ++i) {
            Interpolator interp = DXNewInterpolator((Object)field, modes[i], 0);
            CHECK(interp);
            CHECK(DXLocalizeInterpolator(interp));
            int remaining = 4;
            float result[] = {-1, -1, -1, -1};
            CHECK(DXInterpolate(interp, &remaining, samples, result));
            CHECK(remaining == 1 && result[3] == -1);
            for (int j = 0; j < 3; ++j)
                CHECK(fabsf(result[j] - expected[j]) < 1e-5f);

            Interpolator copy = (Interpolator)DXCopy((Object)interp, COPY_STRUCTURE);
            CHECK(copy && copy != interp);
            CHECK(DXDelete((Object)interp));
            remaining = 1;
            CHECK(DXInterpolate(copy, &remaining, samples + 1, result));
            CHECK(remaining == 0 && fabsf(result[0] - expected[1]) < 1e-5f);
            CHECK(DXDelete((Object)copy));
        }
        CHECK(DXDelete((Object)field));
    }
}

static void field_insert_and_swap(void)
{
    Field field = DXNewField();
    int values[] = {11, 22};
    Array a = DXNewArray(TYPE_INT, CATEGORY_REAL, 0);
    Array b = DXNewArray(TYPE_INT, CATEGORY_REAL, 0);
    CHECK(field && a && b);
    CHECK(DXAddArrayData(a, 0, 1, values));
    CHECK(DXAddArrayData(b, 0, 1, values + 1));
    CHECK(DXInsert((Object)field, (Object)a, "first"));
    CHECK(DXInsert((Object)field, (Object)b, "second"));
    CHECK(DXGetComponentValue(field, "first") == (Object)a);
    CHECK(DXSwap((Object)field, "first", "second"));
    CHECK(DXGetComponentValue(field, "first") == (Object)b);
    CHECK(DXGetComponentValue(field, "second") == (Object)a);
    CHECK(!DXSwap((Object)field, "first", "absent"));
    CHECK(DXGetError() == ERROR_MISSING_DATA);
    DXResetError();
    CHECK(DXGetComponentValue(field, "first") == (Object)b);
    CHECK(DXDelete((Object)field));
}

static void surface_components(void)
{
    Field surface = DXNewField();
    CHECK(surface);
    Point square[] = {{0, 0, 0}, {0, 1, 0}, {1, 0, 0}, {1, 1, 0}};
    Quadrilateral quad = {0, 1, 2, 3};
    RGBColor front[] = {{1, 0, 0}, {0, 1, 0}, {0, 0, 1}};
    RGBColor back[] = {{0, .5, 0}, {0, 0, .5}, {.5, 0, 0}};
    float opacity[] = {.25f, .5f, .75f};
    CHECK(DXAddPoints(surface, 0, 4, square));
    CHECK(DXAddQuad(surface, 0, quad));
    CHECK(DXAddFrontColors(surface, 0, 3, front));
    CHECK(DXAddFrontColor(surface, 3, DXRGB(1, 1, 0)));
    CHECK(DXAddBackColors(surface, 0, 3, back));
    CHECK(DXAddBackColor(surface, 3, DXRGB(.25, .25, .25)));
    CHECK(DXAddOpacities(surface, 0, 3, opacity));
    CHECK(DXAddOpacity(surface, 3, 1));
    CHECK(DXAddFaceNormal(surface, 0, DXVec(0, 0, 1)));
    CHECK(DXEndField(surface));

    char *dependency;
    Array normals = (Array)DXGetComponentValue(surface, "normals");
    CHECK(normals && DXGetStringAttribute((Object)normals, "dep", &dependency));
    CHECK(strcmp(dependency, "connections") == 0);
    Vector *normal_data = DXGetArrayData(normals);
    CHECK(normal_data);
    check_point(normal_data[0], DXVec(0, 0, 1));
    CHECK(DXGetConnections(surface, "quads"));
    CHECK(!DXGetConnections(surface, "triangles"));

    const char *color_components[] = {"front colors", "back colors"};
    for (size_t side = 0; side < sizeof(color_components) / sizeof(color_components[0]); ++side) {
        Array colors = (Array)DXGetComponentValue(surface, (char *)color_components[side]);
        int count;
        CHECK(colors && DXGetArrayInfo(colors, &count, NULL, NULL, NULL, NULL) && count == 4);
        CHECK(DXGetStringAttribute((Object)colors, "dep", &dependency));
        CHECK(strcmp(dependency, "positions") == 0);
        RGBColor *entries = DXGetArrayData(colors);
        RGBColor expected = side == 0 ? DXRGB(1, 1, 0) : DXRGB(.25, .25, .25);
        CHECK(entries && entries[3].r == expected.r && entries[3].g == expected.g &&
              entries[3].b == expected.b);
    }
    Array opacities = (Array)DXGetComponentValue(surface, "opacities");
    CHECK(opacities);
    float *values = DXGetArrayData(opacities);
    CHECK(values && values[0] == .25f && values[1] == .5f && values[2] == .75f && values[3] == 1);
    CHECK(DXDelete((Object)surface));

    Field volume = DXNewField();
    Point corners[] = {{0, 0, 0}, {1, 0, 0}, {0, 1, 0}, {0, 0, 1}};
    Tetrahedron cell = {0, 1, 2, 3};
    CHECK(volume && DXAddPoints(volume, 0, 4, corners));
    CHECK(DXAddTetrahedron(volume, 0, cell));
    CHECK(DXEndField(volume));
    Array tetrahedra = DXGetConnections(volume, "tetrahedra");
    CHECK(tetrahedra && DXTypeCheck(tetrahedra, TYPE_INT, CATEGORY_REAL, 1, 4));
    int *indices = DXGetArrayData(tetrahedra);
    CHECK(indices && indices[0] == 0 && indices[1] == 1 && indices[2] == 2 && indices[3] == 3);
    CHECK(DXDelete((Object)volume));
}

static void reserve_overwrite_append_and_trim(void)
{
    static const int capacities[] = {1, 16, 512};
    for (size_t i = 0; i < sizeof(capacities) / sizeof(capacities[0]); ++i) {
        Array array = DXNewArray(TYPE_INT, CATEGORY_REAL, 1, 2);
        int values[][2] = {{1, 3}, {5, 7}, {9, 11}};
        int replacement[] = {13, 17};
        int extra[] = {19, 23};
        int expected[][2] = {{1, 3}, {13, 17}, {9, 11}, {19, 23}};
        int count;

        CHECK(array && DXAllocateArray(array, capacities[i]));
        CHECK(DXGetArrayInfo(array, &count, NULL, NULL, NULL, NULL) && count == 0);
        CHECK(DXAddArrayData(array, 0, 3, values));
        CHECK(DXAddArrayData(array, 1, 1, replacement));
        CHECK(DXGetArrayInfo(array, &count, NULL, NULL, NULL, NULL) && count == 3);
        CHECK(DXAddArrayData(array, 3, 1, extra) && DXTrim(array));
        CHECK(DXGetArrayInfo(array, &count, NULL, NULL, NULL, NULL) && count == 4);
        CHECK(DXGetItemSize(array) == 2 * sizeof(int));

        Pointer local = DXGetArrayDataLocal(array);
        CHECK(local && memcmp(local, expected, sizeof(expected)) == 0);
        CHECK(DXFreeArrayDataLocal(array, local) && DXDelete((Object)array));
    }
}

static void projection_queries_and_copy(void)
{
    Camera original = DXNewCamera();
    CHECK(original && DXSetView(original, DXPt(0, 0, 10), DXPt(0, 0, 0), DXVec(0, 1, 0)));
    CHECK(DXSetResolution(original, 96, 1));
    CHECK(DXSetOrthographic(original, 12, 0.5));
    Camera copy = (Camera)DXCopy((Object)original, COPY_STRUCTURE);
    CHECK(copy && copy != original && DXSetPerspective(copy, 0.75, 0.25));

    int width, height;
    float view_width, aspect;
    CHECK(DXGetCameraResolution(original, &width, &height) && width == 96 && height == 48);
    CHECK(DXGetCameraResolution(copy, &width, &height) && width == 96 && height == 24);
    CHECK(DXGetOrthographic(original, &view_width, NULL) && view_width == 12);
    CHECK(DXGetPerspective(copy, NULL, &aspect) && aspect == 0.25);
    CHECK(!DXGetPerspective(original, NULL, NULL) && DXGetError() == ERROR_NONE);
    CHECK(!DXGetOrthographic(copy, NULL, NULL) && DXGetError() == ERROR_NONE);

    check_point(DXApply(DXPt(1, 2, 3), DXGetCameraRotation(original)), DXPt(1, 2, -7));
    Matrix matrix = DXGetCameraMatrix(original);
    Matrix no_fuzz = DXGetCameraMatrixWithFuzz(original, 0.0);
    Point p = DXPt(1, 2, 3);
    check_point(DXApply(p, matrix), DXApply(p, no_fuzz));
    CHECK(DXDelete((Object)copy) && DXDelete((Object)original));
}

static void light_subclass_queries(void)
{
    typedef Light (*LightQuery)(Light, Vector *, RGBColor *);
    Vector direction = DXVec(0, 3, 4);
    RGBColor expected = DXRGB(0.125, 0.375, 0.625);
    Light lights[] = {
        DXNewDistantLight(direction, expected),
        DXNewCameraDistantLight(direction, expected),
    };
    LightQuery queries[] = { DXQueryDistantLight, DXQueryCameraDistantLight };

    for (int i = 0; i < 2; ++i) {
        Vector actual_direction;
        RGBColor actual_color;
        CHECK(lights[i] && queries[i](lights[i], &actual_direction, NULL) == lights[i]);
        check_point(actual_direction, DXVec(0, 0.6, 0.8));
        CHECK(queries[i](lights[i], NULL, &actual_color) == lights[i]);
        CHECK(actual_color.r == expected.r && actual_color.g == expected.g && actual_color.b == expected.b);
        CHECK(!queries[1 - i](lights[i], NULL, NULL) && !DXQueryAmbientLight(lights[i], NULL));
        CHECK(DXGetError() == ERROR_NONE);
        CHECK(DXDelete((Object)lights[i]));
    }
}

static void memory_arena_queries(void)
{
    ulong small, large, local;
    Pointer small_base, large_base, local_base;
    CHECK(DXGetMemorySize(&small, &large, &local));
    CHECK(DXGetMemoryBase(&small_base, &large_base, &local_base));
    CHECK(!small || small_base);
    CHECK(!large || large_base);
    CHECK(!local || local_base);

    ulong size;
    Pointer base;
    CHECK(DXGetMemorySize(NULL, &size, NULL) && size == large);
    CHECK(DXGetMemoryBase(NULL, &base, NULL) && base == large_base);
    CHECK(DXGetMemorySize(NULL, NULL, &size) && size == local);
    CHECK(DXGetMemoryBase(NULL, NULL, &base) && base == local_base);
}

static void typed_attribute_replacement(void)
{
    Object object = (Object)DXNewField();
    int integer;
    float fractional;
    char *string;
    CHECK(object && DXSetIntegerAttribute(object, "units", 13));
    CHECK(DXGetIntegerAttribute(object, "units", &integer) && integer == 13);
    CHECK(DXSetFloatAttribute(object, "units", 0.375));
    CHECK(DXGetFloatAttribute(object, "units", &fractional) && fractional == 0.375);
    CHECK(DXSetStringAttribute(object, "units", "kPa"));
    CHECK(DXGetStringAttribute(object, "units", &string) && strcmp(string, "kPa") == 0);
    CHECK(DXDeleteAttribute(object, "units") && !DXGetAttribute(object, "units"));
    CHECK(DXDelete(object));
}

int main(void)
{
    static const struct {
        const char *name;
        void (*run)(void);
    } tests[] = {
        { "connectivity and cofactors", connectivity_and_cofactors },
        { "vectors and matrices", vectors_and_matrices },
        { "explicit array", explicit_array },
        { "compact array handles", compact_array_handles },
        { "grid arrays", grid_arrays },
        { "byte array arithmetic", byte_array_arithmetic },
        { "attributes and copies", attributes_and_copies },
        { "component storage contracts", component_storage_contracts },
        { "group and series", group_and_series },
        { "array conversion", array_conversion },
        { "conditional cull", conditional_cull },
        { "invalid elements", invalid_elements },
        { "hash table updates", hash_table_updates },
        { "segmented list", segmented_list },
        { "cameras and lights", cameras_and_lights },
        { "wrappers", wrappers },
        { "statistics by type and shape", statistics_by_type_and_shape },
        { "widening conversions", widening_conversions },
        { "runtime interfaces", runtime_interfaces },
        { "cache lifecycle", cache_lifecycle },
        { "task arguments and abort", task_arguments_and_abort },
        { "field geometry and mutation", field_geometry_and_mutation },
        { "images and RGB output", images_and_rgb_output },
        { "call module", call_module },
        { "interpolation on regular grids", interpolation_on_regular_grids },
        { "interpolation on irregular lines", interpolation_on_irregular_lines },
        { "field insert and swap", field_insert_and_swap },
        { "surface components", surface_components },
        { "product and mesh layouts", product_and_mesh_layouts },
        { "nested part processing", nested_part_processing },
        { "string lists and attributes", string_lists_and_attributes },
        { "reserve, overwrite, append and trim", reserve_overwrite_append_and_trim },
        { "projection queries and copy", projection_queries_and_copy },
        { "light subclass queries", light_subclass_queries },
        { "memory arena queries", memory_arena_queries },
        { "typed attribute replacement", typed_attribute_replacement },
    };

    DXInitModules();
    DXSetErrorExit(0);
    for (size_t i = 0; i < sizeof(tests) / sizeof(tests[0]); ++i) {
        printf("libDX API test: %s\n", tests[i].name);
        fflush(stdout);
        tests[i].run();
        CHECK(DXGetError() == ERROR_NONE);
    }
    return EXIT_SUCCESS;
}
