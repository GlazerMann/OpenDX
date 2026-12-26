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

int main(void)
{
    static const struct {
        const char *name;
        void (*run)(void);
    } tests[] = {
        { "vectors and matrices", vectors_and_matrices },
        { "explicit array", explicit_array },
        { "compact array handles", compact_array_handles },
        { "grid arrays", grid_arrays },
        { "attributes and copies", attributes_and_copies },
        { "group and series", group_and_series },
        { "array conversion", array_conversion },
        { "invalid elements", invalid_elements },
        { "hash table updates", hash_table_updates },
        { "segmented list", segmented_list },
        { "cameras and lights", cameras_and_lights },
        { "wrappers", wrappers },
        { "statistics by type and shape", statistics_by_type_and_shape },
        { "widening conversions", widening_conversions },
        { "cache lifecycle", cache_lifecycle },
        { "task arguments and abort", task_arguments_and_abort },
        { "field geometry and mutation", field_geometry_and_mutation },
        { "images and RGB output", images_and_rgb_output },
        { "call module", call_module },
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
