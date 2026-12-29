/***********************************************************************/
/* Open Visualization Data Explorer                                    */
/* (C) Copyright IBM Corp. 1989,1999                                   */
/* ALL RIGHTS RESERVED                                                 */
/* This code licensed under the                                        */
/*    "IBM PUBLIC LICENSE - Open Visualization Data Explorer"          */
/***********************************************************************/

#include <dxconfig.h>
#include "../base/defines.h"

/*---------------------------------------------------------------------*
 |                                stack.c                              |
 |                           -------------------                       |
 |                                                                     |
 *---------------------------------------------------------------------*/

#ifdef OS2
#include <stdlib.h>
#include <types.h>
#endif
#include <stdio.h>
#include <limits.h>
#include <string.h>
#include <Xm/Xm.h>
#include "help.h"


/*--------------------------------------------------------------------------*
 |                               New Stack                                  |
 *--------------------------------------------------------------------------*/


Stack *NewStack()
{
  Stack *list;

  list = (Stack *) XtMalloc(sizeof(Stack));

  list->top = NULL;
  list->bottom = NULL;
  list->current = NULL;
  list->length = 0;
  return(list);
}



/*--------------------------------------------------------------------------*
 |                                  Top                                     |
 *--------------------------------------------------------------------------*/
char *Top(Stack *stack)
{
 return(stack->top->value);
}

/*--------------------------------------------------------------------------*
 |                                  Pop                                     |
 *--------------------------------------------------------------------------*/

void Pop(Stack *stack)
{
  /* Retain the default entry. */
  if (!stack || stack->length <= 1)
    return;

  EntryType *entry = stack->top;
  stack->top = entry->prev;
  stack->top->next = NULL;
  stack->current = stack->top;
  stack->length--;
  XtFree(entry->value);
  XtFree((char *)entry);
}

/*--------------------------------------------------------------------------*
 |                                  Push                                    |
 *--------------------------------------------------------------------------*/


void Push(Stack *stack, char *value)
{
  EntryType *NewEntry;
  if (!stack || !value)
    return;

  size_t length = strlen(value);
  if (length >= UINT_MAX) {
    XtWarning("Help stack value is too long");
    return;
  }
  NewEntry = (EntryType *)XtMalloc(sizeof(EntryType));
  NewEntry->value = XtMalloc(length + 1);
  memcpy(NewEntry->value, value, length + 1);

  if (stack->top == NULL) {
      NewEntry->next = NULL;
      NewEntry->prev = NULL;
      stack->top = NewEntry;
      stack->bottom = NewEntry;
      stack->current = NewEntry;
  } else {
      stack->top->next = NewEntry;
      NewEntry->next = NULL;
      NewEntry->prev = stack->top;
      stack->top = NewEntry;
  }
  stack->length++;
}

void FreeStack(Stack *stack)
{
  if (!stack)
    return;

  while (stack->top) {
    EntryType *entry = stack->top;
    stack->top = entry->prev;
    XtFree(entry->value);
    XtFree((char *)entry);
  }
  XtFree((char *)stack);
}

