//------------------------------------------------------------------
//
// File: DhField.h
//
// Purpose: Definition of the class that handles fields.
//
// Version: $Id: DhField.h,v 1.2 2003/10/08 04:49:46 ijs Exp $
//
// dxhdf5 project, University of Colorado
//
//------------------------------------------------------------------

#ifndef _DHFIELD_H
#define _DHFIELD_H

#include "DhOpenDX.h"
#include "DhGeneral.h"
#include "DhDXDebug.h"
#include "DhDXException.h"
#include <sstream>
#include <vector>

/**
 * This class creates an empty field.
 *
 * The purpose of this class is to manage a field cleanly.  The
 * process of creating a field might not be completed successfully.
 * The process is composed of a few stages (creating the "positions"
 * component, etc.), where each stage may fail.  In this case the
 * effects of the stages executed successfully up to the point of
 * failure should be deleted.  */

class DhField
{
 public:
  /**
   * Constructor
   *
   * @param _debugObj the debug object
   *
   */
  DhField(DhDXDebug &_debugObj);

  /**
   * Destructor
   *
   * Delete the field unless ownership was explicitly transferred.
   */
  virtual ~DhField();

  /**
   * Returns the field.
   *
   * @return the object of OpenDX type 'Field'
   */
   Field getField();
   // Transfer the completed field to the caller.
   Field releaseField();

  /**
   * Completes the field.
   *
   * This member function calls the OpenDX function DXEndField and
   * sets the "true" value of the flag "completed".
   */
  void complete();


 protected:
  /**
   * Stores the field.
   */
  Field field;

  /**
   * A flag that tells the field has been completed.  The "true" value
   * of the variable indicates that the field has been completed.  The
   * "false" value, indicates that the field has not been completed
   * yet.  */
  bool completed;

 private:
  /**
   * Disabled.  Not implemented.
   */
  DhField(const DhField &);
  
  /**
   * Disabled.  Not implemented.
   */
  DhField &operator=(const DhField &);

  /**
   * Creates an empty field.
   */
  void create();
  
  /**
   * Stores the debug object.
   */
  DhDXDebug &debugObj;
};

#endif

