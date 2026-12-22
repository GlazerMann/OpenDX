//------------------------------------------------------------------
//
// File: ImportHDF5Field.cpp
//
// Purpose: The module for reading a field or a slab of a field
//          from an HDF5 file.
//
// Version: $Id: ImportHDF5Field.cpp,v 1.15 2004/10/23 21:31:29 ijs Exp $
//
// dxhdf5 project, University of Colorado
//
//------------------------------------------------------------------

#include "Dh.h"
#include <H5Cpp.h>
#include <string>
#include <vector>
#include <exception>

#define MODULE_NAME "ImportHDF5Field"

#define I1_NAME "filename"
#define I2_NAME "fieldname"
#define I3_NAME "lowercorner"
#define I4_NAME "thickness"
#define I5_NAME "stride"
#define I6_NAME "vectorimport"

#define O1_NAME "field"

char *slab_input_names[] = {I3_NAME, I4_NAME, I5_NAME};

extern "C" Error DXAddModule (char *, ...);
extern "C" Error m_ImportHDF5Field(Object *, Object *);

// register the module
void r_ImportHDF5Field()
{
  DXAddModule(MODULE_NAME, m_ImportHDF5Field, 0,
	      6, I1_NAME, I2_NAME, I3_NAME,
	      I4_NAME, I5_NAME, I6_NAME, 
	      1, O1_NAME);
}


void DhHandleBasicException(DhBasicException &exception) {  
  switch(exception.getErrorCode())
    {
    case DHH5SLAB_NE_NDIMS:
      {
	DXSetError(ERROR_BAD_PARAMETER,
		   "Inputs '%s', '%s' and '%s' "
		   "can be either NULL or a list of integers.  If "
		   "more than one input is a list, then all the "
		   "lists (inputs that are not NULL) must contain "
		   "the same number of integers.",
		   I3_NAME, I4_NAME, I5_NAME);
	break;
      }
      
    case DHH5SLAB_NONPOSITIVE_VALUE:
      {
	DXSetError(ERROR_BAD_PARAMETER,
		   "Input '%s' must contain only positive values.",
		   slab_input_names[exception.getParameter()]);
	break;
      }

    case DHH5SLAB_NEGATIVE_VALUE:
      {
	DXSetError(ERROR_BAD_PARAMETER,
		   "Input '%s' cannot contain negative values.",
		   slab_input_names[exception.getParameter()]);
	break;
      }

    case DHH5HYPERSLAB_TOOBIG_VALUE:
      {
	std::vector< int > parameters = exception.getParameters();

	DXSetError(ERROR_BAD_PARAMETER, 
		   "Input '%s' contains '%i', which is too big. "
		   "It can be at most '%i'.",
		   slab_input_names[parameters[0]],
		   parameters[1],
		   parameters[2]);
	break;
      }

    case DHH5HYPERSLAB_NE_NDIMS:
      {
	std::vector< int > parameters = exception.getParameters();

	DXSetError(ERROR_BAD_PARAMETER, 
		   "The numer of dimensions of the slab described "
		   "by inputs is %i, while the number of dimensions "
		   "of the dataset is %i.  The number of dimensions "
		   "must be equal.",
		   parameters[0], parameters[1]);
	break;
      }

    case DHH5GENERAL_NOT_VECTOR:
      {
	DXSetError(ERROR_DATA_INVALID,
		   "Not a vector.");

	break;
      }

    case DHH5GENERAL_TOOLONG_VECTOR:
      {
	DXSetError(ERROR_DATA_INVALID,
		   "Too long vector.");	

	break;
      }

    case DHH5GENERAL_NO_DATASETS:
      DXSetError(ERROR_DATA_INVALID, "No root-level dataset found; specify a dataset name.");
      break;
    case DHH5GENERAL_TOOMANY_DATASETS:
      DXSetError(ERROR_DATA_INVALID, "Multiple root-level datasets; specify a dataset name.");
      break;
    case DHH5GENERAL_NOTFLOAT_CLASS:
      {
	DXSetError(ERROR_DATA_INVALID,
		   "Not of the float class.");

	break;
      }
    default:
      DXSetError(ERROR_INTERNAL, "Unhandled HDF5 import error (%d).", exception.getErrorCode());
      break;
    }
}

// the main function of the module
extern "C" Error m_ImportHDF5Field (Object *in, Object *out) {
  Error error = OK;
  *out = NULL;

  H5::Exception::dontPrint();

  try
    {
      DhDXDebug debugObj;
      debugObj.pushPrefix(MODULE_NAME);
      
      DhDXStringInput fileName(I1_NAME, 0, in);
      DhDXStringInput fieldName(I2_NAME, 1, in);
      DhDXIntVecInput lowerCorner(I3_NAME, 2, in);
      DhDXIntVecInput thickness(I4_NAME, 3, in);
      DhDXIntVecInput stride(I5_NAME, 4, in);
      DhDXIntInput vectorImport(I6_NAME, 5, in);
      
      // print the gotten inputs for debugging
      debugObj.sendMessage(fileName.print());
      debugObj.sendMessage(fieldName.print());
      debugObj.sendMessage(lowerCorner.print());
      debugObj.sendMessage(thickness.print());
      debugObj.sendMessage(stride.print());
      debugObj.sendMessage(vectorImport.print());
      
      // construct a slab
      DhH5Slab slab;

      // convert the inputs, so that it can be passed to DhH5Slab
      {
	std::vector < hssize_t > _lowerCorner(lowerCorner.getValue().size());
	std::vector < hsize_t > _thickness(thickness.getValue().size());
	std::vector < hsize_t > _stride(stride.getValue().size());

	for (unsigned int i = lowerCorner.getValue().size(); i--;)
	  _lowerCorner[i] = (hssize_t) lowerCorner.getValue()[i];
        for (unsigned int i = thickness.getValue().size(); i--;) {
          if (thickness.getValue()[i] <= 0)
            throw DhBasicException(DHH5SLAB_NONPOSITIVE_VALUE, 1);
          _thickness[i] = static_cast<hsize_t>(thickness.getValue()[i]);
        }
        for (unsigned int i = stride.getValue().size(); i--;) {
          if (stride.getValue()[i] <= 0)
            throw DhBasicException(DHH5SLAB_NONPOSITIVE_VALUE, 2);
          _stride[i] = static_cast<hsize_t>(stride.getValue()[i]);
        }
	
	slab.set(_lowerCorner, _thickness, _stride);
      }
      
      // load the given slab from the dataset
      DhHDF5GridField field(debugObj);

      field.create(fileName.getValue(), fieldName.getValue(), 
		   slab, vectorImport.getValue());
      
      // return the field
      (*out) = (Object)field.releaseField();
      
      debugObj.popPrefix();
    }  

  // catch basic exceptions
  catch (DhBasicException &exception) {
    DhHandleBasicException(exception);
    error = ERROR;
  }

  // catch exceptions that were generated by the interface to OpenDX
  catch (DhDXException &exception) {
    DXSetError(exception.getErrorCode(),
	"%s", exception.getErrorMessage().c_str());
    error = ERROR;
  }

  // catch exceptions that were generated by HDF5
  catch (H5::Exception &exception) {
    DXSetError(ERROR_UNEXPECTED,
	"%s", exception.getCDetailMsg());
    error = ERROR;
  }

  catch (const std::exception &exception) {
    DXSetError(ERROR_INTERNAL, "%s", exception.what());
    error = ERROR;
  }

  catch (...) {
    DXSetError(ERROR_INTERNAL,
	"There was an internal error.");
    error = ERROR;
  }

// All done
  return error;

}
