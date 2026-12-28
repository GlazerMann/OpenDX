/*
 * (C) COPYRIGHT International Business Machines Corp. 1995
 *
 * Permission to use, copy, modify, and distribute this software and its
 * documentation for any purpose and without fee is hereby granted,
 * provided that the above copyright notice appear in all copies and that
 * both that copyright notice and this permission notice appear in
 * supporting documentation, and that the name of IBM not be
 * used in advertising or publicity pertaining to distribution of the
 * software without specific prior written permission.
 *
 * THE SOFTWARE IS PROVIDED "AS-IS" AND WITHOUT WARRANTY OF ANY KIND,
 * EXPRESS, IMPLIED OR OTHERWISE, INCLUDING WITHOUT LIMITATION, ANY
 * WARRANTY OF MERCHANTABILITY OR FITNESS FOR A PARTICULAR PURPOSE.
 *
 * IBM DISCLAIMS ALL WARRANTIES WITH REGARD TO THIS SOFTWARE, INCLUDING
 * ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR
 * PURPOSE. IN NO EVENT SHALL IBM BE LIABLE FOR ANY SPECIAL, INDIRECT
 * OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS
 * OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE
 * OR OTHER TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE
 * OR PERFORMANCE OF THIS SOFTWARE.
 */


#include <errno.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "dxf.h"
#include "entity.h"

extern int debug = 0;
extern int debug_detail = 0;

/*
 * Routines in this file handle reading in the table section of
 * the DXF file.
 */

#define MAX_TABLES 8
DXFTable *table_list[MAX_TABLES];

int InitTables(void)
{
  int i;
  
  for (i=0;i<MAX_TABLES;i++) {
    table_list[i] = NULL;
  }
}

void add_table(DXFTable *tab)
{
  if (tab)
    if (tab->type < MAX_TABLES) {
      table_list[tab->type] = tab;
    }
}

int which_table_type(char *value)
{
  if (strstr(value, "VPORT")) return T_VPORT;
  if (strstr(value, "LTYPE")) return T_LTYPE;
  if (strstr(value, "LAYER")) return T_LAYER;
  if (strstr(value, "STYLE")) return T_STYLE;
  if (strstr(value, "VIEW")) return T_VIEW;
  if (strstr(value, "DIMSTYLE")) return T_DIMSTYLE;
  if (strstr(value, "UCS")) return T_UCS;
  if (strstr(value, "APPID")) return T_APPID;
  return -1;
}

DXFTable *get_table(FILE *fpin, char *s, char *value, int *group, int *type)
{
  DXFTable *table;
  char name[sizeof(table->name)];
  int table_type;
  long size = -1;

  /* This better be a table name */
  get_next_group(fpin, REQUIRED, s, value, group, type);
  table_type = which_table_type(value);
  if (table_type == -1) {
    rewind_file();
    return NULL;
  }
  if (table_type != T_LAYER) {
    ignore_table(fpin, s, value, group, type);
    return NULL;
  }
  if (strlen(value) >= sizeof(name)) {
    fprintf(stderr, "DXF layer table name is too long\n");
    ignore_table(fpin, s, value, group, type);
    return NULL;
  }
  memcpy(name, value, strlen(value) + 1);

  /* Read the capacity before the first layer record or ENDTAB. */
  do {
    get_next_group(fpin, REQUIRED, s, value, group, type);
    if (*group == G_INT1) {
      char *end;
      errno = 0;
      size = strtol(value, &end, 10);
      if (errno || end == value || strspn(end, " \t") != strlen(end) ||
          size < 0 || size > INT_MAX) {
        fprintf(stderr, "Invalid DXF layer table record count\n");
        ignore_table(fpin, s, value, group, type);
        return NULL;
      }
    }
  } while (*group != G_FILE_SEP);

  if (strstr(value, "ENDTAB"))
    return NULL;
  if (size < 1 || !strstr(value, "LAYER")) {
    fprintf(stderr, "Invalid DXF layer table header\n");
    ignore_table(fpin, s, value, group, type);
    return NULL;
  }

  table = malloc(sizeof(*table));
  if (!table) {
    fprintf(stderr, "Cannot allocate DXF layer table\n");
    return NULL;
  }
  memcpy(table->name, name, strlen(name) + 1);
  table->type = table_type;
  table->maxRecords = (int)size;
  table->nRecords = 0;
  return get_layer_table(fpin, table);
}

DXFTable *get_layer_table(FILE *fpin, DXFTable *table)
{
  LayerRecord *layers = NULL;
  LayerRecord layer = {0};
  int capacity = 0;
  char s[256], value[256];
  int group, type;

  /* Allocate storage as records arrive. The declared count is an upper bound. */
  while (TRUE) {
    get_next_group(fpin, REQUIRED, s, value, &group, &type);
    switch (group) {
    case G_FILE_SEP: {
      int end_table = strstr(value, "ENDTAB") != NULL;
      if (table->nRecords == table->maxRecords ||
          (!end_table && !strstr(value, "LAYER")))
        goto invalid;
      if (table->nRecords == capacity) {
        int next = capacity >= table->maxRecords - capacity
                     ? table->maxRecords : capacity * 2;
        if (!next)
          next = 1;
        if ((size_t)next > SIZE_MAX / sizeof(*layers))
          goto invalid;
        LayerRecord *grown = realloc(layers, (size_t)next * sizeof(*layers));
        if (!grown)
          goto invalid;
        layers = grown;
        capacity = next;
      }
      layers[table->nRecords++] = layer;
      if (end_table) {
        table->data = layers;
        return table;
      }
      layer = (LayerRecord){0};
      break;
    }
    case G_NAME:
      if (strlen(value) >= sizeof(layer.layer_name))
        goto invalid;
      memcpy(layer.layer_name, value, strlen(value) + 1);
      break;
    case G_INT1:
      layer.flags = strtol(value, NULL, 0);
      break;
    case G_COLOR:
      layer.color = strtol(value, NULL, 0);
      break;
    case G_LINE_TYPE:
      if (strlen(value) >= sizeof(layer.line_type))
        goto invalid;
      memcpy(layer.line_type, value, strlen(value) + 1);
      break;
    default:
      print_group("Layer table:       ", group, value, IGNORE);
    }
  }

invalid:
  fprintf(stderr, "Cannot read DXF layer table\n");
  free(layers);
  free(table);
  if (group != G_FILE_SEP || !strstr(value, "ENDTAB"))
    ignore_table(fpin, s, value, &group, &type);
  return NULL;
}

void ignore_table(FILE *fpin, char *s, char *value, int *group, int *type)
{
  char name[25];

  print_group("Table:             ", *group, value, IGNORE);
  while (TRUE) {
    get_next_group(fpin, REQUIRED, s, value, group, type);
    switch (*group) {
    case G_FILE_SEP:
      if (strstr(value, "ENDTAB")) {
	return;
      }
      break;
    default:
      print_group("Table:             ", *group, value, IGNORE);
    }
  }
  return;
}

int get_int_from_table(int which, char *rec_name, int field)
{
  int i;
  DXFTable *table;
  
  switch (which) {
  case T_LAYER:
    /* look for requested layer */
    table = table_list[T_LAYER];
    if (table) {
      LayerRecord *records = ((LayerRecord *)table->data);
      for (i=0;i<table->nRecords;i++) {
	if (strstr(rec_name, records[i].layer_name)) {
	  switch (field) {
	  case VAL_COLOR:
	    return records[i].color;
	  default:
	    return -1;
	  }
	}
      }
    }
    return -1;
    break;
  default:
    return -1;
  }
}

print_tables(void)
{
  int i, j;

  for (i=0;i<MAX_TABLES;i++) {
    if (table_list[i] != NULL) {
      printf("Tables:\n");
      printf("\tname: %s\n", table_list[i]->name);
      printf("\ttype: %d\n", table_list[i]->type);
      printf("\tnRecords: %d\n", table_list[i]->nRecords);
      printf("\tmaxRecords: %d\n", table_list[i]->maxRecords);
      printf("\tdata: %p\n", table_list[i]->data);
      for (j=0;j<table_list[i]->nRecords;j++) {
	printf("\t\tname: %s color %d\n",
	       ((LayerRecord *)table_list[i]->data)[j].layer_name,
	       ((LayerRecord *)table_list[i]->data)[j].color);
      }
    }
  }
}
