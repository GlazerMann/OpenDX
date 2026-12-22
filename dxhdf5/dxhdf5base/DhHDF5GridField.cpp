//------------------------------------------------------------------
//
// File: DhHDF5GridField.cpp
//
// Purpose: Implementation of the class that loads a field based
//          on a uniform grid from an HDF5 file.
//
// Version: $Id: DhHDF5GridField.cpp,v 1.2 2003/10/08 04:49:47 ijs Exp $
//
// dxhdf5 project, University of Colorado
//
//------------------------------------------------------------------

#include "DhHDF5GridField.h"
#include <limits>

DhHDF5GridField::DhHDF5GridField(DhDXDebug &_debugObj) : 
  DhGridField(_debugObj), file(_debugObj),
  debugObj(_debugObj), vectorImport(0) {}


void DhHDF5GridField::create(const std::string &_fileName,
			     const std::string &_datasetName,
			     const DhH5Slab &_slab, 
			     bool _vectorImport) {

  debugObj.pushPrefix("DhHDF5GridField::create");
  
  // save the parameters
  fileName = _fileName;
  datasetName = _datasetName;
  slab = _slab;
  vectorImport = _vectorImport;

  // open the file
  file.open(fileName, datasetName, slab);
  debugObj.sendMessage("file opened");

  // figure out the type of the OpenDX field
  H5::DataType datasetType = file.getDataType();

  // Check the type of the element type
  switch(datasetType.getClass()) {
  case H5T_FLOAT:
    elementDXType = (datasetType.getSize() <= sizeof(float))
      ? TYPE_FLOAT : TYPE_DOUBLE;
    break;
    
  case H5T_INTEGER:
    elementDXType = TYPE_INT;
    break;
    
  default:
    assert(0);
  }

  // Create a vector with dimension sizes of type "unsigned int".  We
  // need to pass it to DhGridField::create.
  unsigned int tmpRank = file.getNdims();
  std::vector< unsigned int > fieldDims(tmpRank);
  const auto dimensions = file.getDims();
  for (size_t i = tmpRank; i--;) {
    if (dimensions[i] > static_cast<hsize_t>(std::numeric_limits<int>::max()))
      throw DhDXException(ERROR_DATA_INVALID, "Grid dimension exceeds the OpenDX limit.");
    fieldDims[i] = static_cast<unsigned int>(dimensions[i]);
  }

  // We need to make copies of these elements, because we might need
  // to chop off their last elements, if (importVector).
  std::vector< float > fieldOrigin = file.getOrigin();
  std::vector< float > fieldDelta = file.getDelta();
  
  // create the field
  {
    Type type;
    Category category = CATEGORY_REAL;
    int rank;
    int shape;

    if (!vectorImport)
      {
	rank = 0;
	shape = 0;
      }
    else
      {
        if (fieldDims.size() < 2)
          throw DhDXException(ERROR_DATA_INVALID, "Vector imports require a grid dimension and a vector dimension.");
	rank = 1;
	shape = fieldDims.back();
	fieldDims.pop_back();
	fieldOrigin.pop_back();
	fieldDelta.pop_back();
      }

    printDebugInfo();

    debugObj.sendMessage("importing last dimension as a vector: " 
			 + std::string(vectorImport ? "yes" : "no"));

    if (vectorImport)
      debugObj.sendMessage("vector length = " + DhToString(shape));
    
    debugObj.sendMessage("fieldDims = {" +
			 DhPrintVector(fieldDims) + "}");

    debugObj.sendMessage("fieldOrigin = {" +
			 DhPrintVector(fieldOrigin) + "}");
    
    debugObj.sendMessage("fieldDelta = {" +
			 DhPrintVector(fieldDelta) + "}");
    
    DhGridField::create(elementDXType, category, rank, &shape,
			fieldDims, fieldOrigin, fieldDelta);

    debugObj.sendMessage("field created with no data");
  }

  // load the data
  {
    H5::DataType HDF5Type;

    switch(elementDXType) {
    case TYPE_FLOAT:
      HDF5Type.copy(H5::PredType::NATIVE_FLOAT);
      break;
      
    case TYPE_DOUBLE:
      HDF5Type.copy(H5::PredType::NATIVE_DOUBLE);
      break;
      
    case TYPE_INT:
      HDF5Type.copy(H5::PredType::NATIVE_INT);
      break;
      
    default:
      assert(0);
    }

    file.read(getData(), HDF5Type);
  }

  complete();
  debugObj.sendMessage("data read into the field");
  debugObj.sendMessage("field created completely");
  debugObj.popPrefix();
}


void DhHDF5GridField::printDebugInfo() {
  debugObj.pushPrefix("DhHDF5GridField::printDebugInfo");
  
  if (!(datasetName.empty()))
    debugObj.sendMessage("Dataset name is '" + datasetName + "'");
  else
    debugObj.sendMessage("Default dataset name is '" +
			 file.getDatasetName() + "'");

  // Print the name of the type of which the OpenDX field will be
  // made.
  {
    std::string typeString;
    
    switch(elementDXType) {
    case TYPE_FLOAT:
      typeString = "TYPE_FLOAT";
      break;
      
    case TYPE_DOUBLE:
      typeString = "TYPE_DOUBLE";
      break;
      
    case TYPE_INT:
      typeString = "TYPE_INT";
      break;
      
    default:
      assert(0);
    }
    
    debugObj.sendMessage("OpenDX field is of type '" + typeString + "'");
  }

  debugObj.popPrefix();
}
