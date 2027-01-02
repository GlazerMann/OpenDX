//------------------------------------------------------------------
//
// File: ImportHDF5Species.cpp
//
// Purpose: The module for importing from an HDF5 file particles
//          that satisfy given conditions.
//
// Version: $Id: ImportHDF5Species.cpp,v 1.7 2003/10/07 05:17:28 ijs Exp $
//
// dxhdf5 project, University of Colorado
//
//------------------------------------------------------------------

#include "Dh.h"
#include <H5Cpp.h>
#include <string>
#include <vector>
#include <exception>
#include <random>

#define MODULE_NAME "ImportHDF5Species"

#define I1_NAME "filename"
#define I2_NAME "datasetname"

#define I3_NAME "x0min"
#define I4_NAME "x0max"
#define I5_NAME "x1min"
#define I6_NAME "x1max"
#define I7_NAME "x2min"
#define I8_NAME "x2max"

#define I9_NAME "u0min"
#define I10_NAME "u0max"
#define I11_NAME "u1min"
#define I12_NAME "u1max"
#define I13_NAME "u2min"
#define I14_NAME "u2max"

#define I15_NAME "stride"
#define I16_NAME "random"
#define I17_NAME "seed"

#define O1_NAME "field"

extern "C" Error DXAddModule (char *, ...);
extern "C" Error m_ImportHDF5Species(Object *, Object *);

void r_ImportHDF5Species()
{
  DXAddModule(MODULE_NAME, m_ImportHDF5Species, 0,
	      17, I1_NAME, I2_NAME, I3_NAME, I4_NAME,
	      I5_NAME, I6_NAME, I7_NAME, I8_NAME,
	      I9_NAME, I10_NAME, I11_NAME, I12_NAME,
	      I13_NAME, I14_NAME, I15_NAME, I16_NAME, I17_NAME,
	      1, O1_NAME);
}

class ParticleLimit {
  std::string name;
  double value = 0;
  bool missing;
public:
  ParticleLimit(const char *label, int index, Object *in)
    : name(label), missing(!in[index]) {
    if (!missing && !DXExtractParameter(in[index], TYPE_DOUBLE, 0, 1, (Pointer)&value))
      throw DhDXException(ERROR_BAD_PARAMETER, name + " must be a real scalar.");
  }
  bool isNull() const { return missing; }
  double getValue() const { return value; }
  std::string print() const {
    return name + "=" + (missing ? "(null)" : DhToString(value));
  }
};

// the main function of the module
extern "C" Error m_ImportHDF5Species (Object *in, Object *out)
{
  Error error = OK;
  *out = NULL;

  H5::Exception::dontPrint();

  try
    {
      DhDXDebug debugObj;
      debugObj.pushPrefix(MODULE_NAME);
      
      DhDXStringInput fileName(I1_NAME, 0, in);
      DhDXStringInput datasetName(I2_NAME, 1, in);

      ParticleLimit x0min(I3_NAME, 2, in);
      ParticleLimit x0max(I4_NAME, 3, in);
      ParticleLimit x1min(I5_NAME, 4, in);
      ParticleLimit x1max(I6_NAME, 5, in);
      ParticleLimit x2min(I7_NAME, 6, in);
      ParticleLimit x2max(I8_NAME, 7, in);

      ParticleLimit u0min(I9_NAME, 8, in);
      ParticleLimit u0max(I10_NAME, 9, in);
      ParticleLimit u1min(I11_NAME, 10, in);
      ParticleLimit u1max(I12_NAME, 11, in);
      ParticleLimit u2min(I13_NAME, 12, in);
      ParticleLimit u2max(I14_NAME, 13, in);

      DhDXIntInput stride(I15_NAME, 14, in);
      DhDXIntInput random(I16_NAME, 15, in);
      DhDXIntInput seed(I17_NAME, 16, in);

      // print the gotten inputs for debugging
      debugObj.sendMessage(fileName.print());
      debugObj.sendMessage(datasetName.print());

      debugObj.sendMessage(x0min.print());
      debugObj.sendMessage(x0max.print());
      debugObj.sendMessage(x1min.print());
      debugObj.sendMessage(x1max.print());
      debugObj.sendMessage(x2min.print());
      debugObj.sendMessage(x2max.print());

      debugObj.sendMessage(u0min.print());
      debugObj.sendMessage(u0max.print());
      debugObj.sendMessage(u1min.print());
      debugObj.sendMessage(u1max.print());
      debugObj.sendMessage(u2min.print());
      debugObj.sendMessage(u2max.print());

      debugObj.sendMessage(stride.print());
      debugObj.sendMessage(random.print());

      DhDXH5PtclField field(debugObj);

      // set minimum positions
      if (!x0min.isNull()) field.setXmin(0, x0min.getValue());
      if (!x1min.isNull()) field.setXmin(1, x1min.getValue());
      if (!x2min.isNull()) field.setXmin(2, x2min.getValue());
      // set minimum velocities
      if (!u0min.isNull()) field.setUmin(0, u0min.getValue());
      if (!u1min.isNull()) field.setUmin(1, u1min.getValue());
      if (!u2min.isNull()) field.setUmin(2, u2min.getValue());
      // set maximum positions
      if (!x0max.isNull()) field.setXmax(0, x0max.getValue());
      if (!x1max.isNull()) field.setXmax(1, x1max.getValue());
      if (!x2max.isNull()) field.setXmax(2, x2max.getValue());
      // set maximum velocities
      if (!u0max.isNull()) field.setUmax(0, u0max.getValue());
      if (!u1max.isNull()) field.setUmax(1, u1max.getValue());
      if (!u2max.isNull()) field.setUmax(2, u2max.getValue());

      // set random properties
      if (!random.isNull()) {
        if (!seed.isNull() && seed.getValue() < 0)
          throw DhDXException(ERROR_BAD_PARAMETER, "The sampling seed cannot be negative.");
        const unsigned int value = seed.isNull() ? std::random_device{}()
          : static_cast<unsigned int>(seed.getValue());
        field.setRandom(random.getValue(), value);
      }
      
      // set stride
      if (!stride.isNull()) field.setStride(stride.getValue());

      field.create(fileName.getValue(), datasetName.getValue());
      
      (*out) = (Object) field.releaseField();

      debugObj.popPrefix();
    }  

  catch (const DhBasicException &exception) {
    if (exception.getErrorCode() == DHH5GENERAL_NO_DATASETS)
      DXSetError(ERROR_DATA_INVALID, "No root-level dataset found; specify a dataset name.");
    else if (exception.getErrorCode() == DHH5GENERAL_TOOMANY_DATASETS)
      DXSetError(ERROR_DATA_INVALID, "Multiple root-level datasets; specify a dataset name.");
    else
      DXSetError(ERROR_INTERNAL, "Unhandled HDF5 import error (%d).", exception.getErrorCode());
    error = ERROR;
  }

  // catch exceptions that were generated by the interface to OpenDX
  catch (DhDXException &exception)
    {
      DXSetError(exception.getErrorCode(),
		 "%s", exception.getErrorMessage().c_str());

      error = ERROR;
    }

  // catch exceptions that were generated by HDF5
  catch (H5::Exception &exception)
    {
      DXSetError(ERROR_UNEXPECTED,
		 "%s", exception.getCDetailMsg());

      error = ERROR;
    }

  catch (const std::exception &exception) {
    DXSetError(ERROR_INTERNAL, "%s", exception.what());
    error = ERROR;
  }

  catch (...)
    {
      DXSetError(ERROR_INTERNAL,
	       "There was an internal error.");

      error = ERROR;
    }
  
  return error;
}
