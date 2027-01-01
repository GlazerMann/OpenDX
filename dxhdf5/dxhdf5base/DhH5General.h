//-----------------------------------------------------------------------------
//
// File: DhH5General.h
//
// Purpose: Contains macros, defines and global functions that 
//          use HDF5.
//
// Version: $Id: DhH5General.h,v 1.1 2003/10/06 23:06:44 ijs Exp $
//
// dxhdf5 Project, University of Colorado
//
//-----------------------------------------------------------------------------

#ifndef _DHH5GENERAL_H
#define _DHH5GENERAL_H

#include "DhBasicException.h"
#include <H5Cpp.h>
#include <vector>
#include <list>

#define DHH5GENERAL_NOT_VECTOR 6001
#define DHH5GENERAL_TOOLONG_VECTOR 6002
#define DHH5GENERAL_NOTFLOAT_CLASS 6003

/**
 * Reads the attribute into a vector.  The attribute must be a vector
 * of values of the H5T_FLOAT class.  The number of elements in the
 * attribute cannot be greater than the number of elements of the
 * vector.
 *
 * @return the number of elements read
 */

std::vector < double > DhH5readFloatVecAttribute(H5::Attribute &attribute);

#define DHH5GENERAL_TOOMANY_DATASETS 6004
#define DHH5GENERAL_NO_DATASETS 6005

/**
 * The function finds the name of the dafault dataset.  The default
 * dataset is the only dataset in the file.  If there is more than one
 * dataset, the DHH5GENERAL_TOOMANY_DATASETS exception is thrown.  If
 * there is no dataset, the DHH5GENERAL_NO_DATASETS exception is
 * thrown.*/

std::string DhH5GetDefaultDatasetName(H5::H5File &file);

#endif
