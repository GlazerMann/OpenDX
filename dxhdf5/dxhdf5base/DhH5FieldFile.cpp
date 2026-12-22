//------------------------------------------------------------------
//
// File: DhH5FieldFile.cpp
//
// Purpose: Implementation of the class for handling an HDF5 file that
//          contains a field based on a uniform grid.
//
// Version: $Id: DhH5FieldFile.cpp,v 1.7 2006/11/11 18:53:41 ijs Exp $
//
// dxhdf5 project, University of Colorado
//
//------------------------------------------------------------------

#include "DhH5FieldFile.h"

DhH5FieldFile::DhH5FieldFile(DhDXDebug &_debugObj) : debugObj(_debugObj) {}


void DhH5FieldFile::open(const std::string _fileName,
	const std::string _datasetName, const DhH5Slab &_slab) {
// write the parameters
  fileName = _fileName;
  datasetName = _datasetName; 
  slab = _slab;
  
  openFile();
  getFileAttr();
  check();
  selectSlab();
  printDebugInfo();
}


void DhH5FieldFile::openFile() {
  debugObj.pushPrefix("DhH5FieldFile::openFile");
  
  // Get the value of the DXDATA environment variable
  std::string DXDATA = (char *)getenv("DXDATA");
  debugObj.sendMessage("DXDATA = " + DXDATA);

  // construct the "tryList", which lists the file names to try
  std::vector<std::string> tryList;
  tryList.push_back(fileName);
  tryList.push_back("./" + fileName);
  
  // search the DXDATA for directories
  std::string::iterator i;
  while(!(DXDATA.empty())) {
    i = std::find(DXDATA.begin(), DXDATA.end(), DH_DIR_SEPARATOR);
    tryList.push_back(std::string(DXDATA.begin(), i) + "/" + fileName);
    if (i != DXDATA.end()) i++;
    DXDATA.erase(DXDATA.begin(), i);
  }
  debugObj.sendMessage("tryList = {" + DhPrintVector(tryList) + "}");

  // try every file in the tryList
  for(std::vector<std::string>::iterator i = tryList.begin(); 
      i != tryList.end(); i++) {
    try {
      H5::H5File _file(*i, H5F_ACC_RDONLY);
    }
    catch(H5::FileIException &) {
      continue;
    }
    
    fileName = *i;
    break;
  }
  
  // finaly open the file!
  try {
    H5::H5File _file(fileName, H5F_ACC_RDONLY);
    file = _file;
  }
  catch(H5::FileIException &) {
    throw DhDXException(ERROR_DATA_INVALID,
			"cannot open file'" + fileName + "'");
  }
  
  debugObj.sendMessage("file '" + fileName + "' opened");
  
  // check if there is the name of the dataset given
  if(datasetName.empty()) {
    debugObj.sendMessage("using the default dataset");
    datasetName = DhH5GetDefaultDatasetName(file);
  }
  
  // get the dataset and the dataspace 
  try {
    dataset = file.openDataSet(datasetName);
  }
  catch(H5::Exception &) {
    throw DhDXException(ERROR_DATA_INVALID,
			"cannot open dataset '" + datasetName + "'");
  }

  debugObj.sendMessage("dataset name = '" + datasetName + "'");
  dataspace = dataset.getSpace();
  debugObj.sendMessage("dataspace obtained");

  debugObj.popPrefix();
}


void DhH5FieldFile::getFileAttr(){
  debugObj.pushPrefix("DhH5FieldFile::getFileAttr");
  
  // get the number of dimensions of the dataset
  ndims = dataspace.getSimpleExtentNdims();

  // get sizes of dimensions
  datasetDims.resize(ndims);  

  debugObj.sendMessage("rank = " + DhToString(datasetDims.size()));

  dataspace.getSimpleExtentDims(&(datasetDims[0]));

  // read the "origin" attribute
  try {
    H5::Attribute originAttr = dataset.openAttribute("origin");
    datasetOrigin = DhH5readFloatVecAttribute(originAttr);
    for(size_t i = datasetOrigin.size(); i < (size_t)ndims; ++i) 
	datasetOrigin.push_back(0.);
  }
  catch(H5::AttributeIException &) {
    datasetOrigin = std::vector<float>(ndims, 0.0);
    debugObj.sendWarning("origin attribute not found");
  }
  
  // read the "delta" attribute
  try {
    H5::Attribute deltaAttr = dataset.openAttribute("delta");
    datasetDelta = DhH5readFloatVecAttribute(deltaAttr);
    for(size_t i = datasetDelta.size(); i < (size_t)ndims; ++i) 
	datasetDelta.push_back(1.);
  }
  catch(H5::AttributeIException &) {
    datasetDelta = std::vector<float>(ndims, 1.0);
    debugObj.sendWarning("delta attribute not found");
  }

  debugObj.popPrefix();
}


void DhH5FieldFile::check() {
  debugObj.pushPrefix("DhH5FieldFile::check");
  
  // make sure the data type is of the "H5T_FLOAT" or "H5T_INTEGER"
  // class
  H5T_class_t typeClass = dataset.getTypeClass(); 

  switch(typeClass) {
  case H5T_FLOAT:
    debugObj.sendMessage("type class is H5T_FLOAT");
    break;
    
  case H5T_INTEGER:
    debugObj.sendMessage("type class is H5T_INTEGER");
    break;

  default:
    throw DhDXException(ERROR_DATA_INVALID,
			"The dataset's type class has "
			"to be H5T_FLOAT or H5T_INTEGER.");
  }
  
  debugObj.popPrefix();
}


void DhH5FieldFile::selectSlab() {
  debugObj.pushPrefix("DhH5FieldFile::selectSlab");
  
  // create hyperslab for the dataset
  hyperslab.set(slab, datasetDims);
  debugObj.sendMessage("hyperslab created");

  slabDims.resize(ndims);
  slabOrigin.resize(datasetOrigin.size());
  slabDelta.resize(datasetDelta.size());

  // calculate the slab dimensions
  for (int i = 0; i < ndims; ++i)
    slabDims[i] = (hyperslab.getBlock()[i] * hyperslab.getCount()[i]);

  // calculate the slab delta and origin
  for (size_t i = 0; i < datasetOrigin.size(); ++i) {
    slabOrigin[i] = datasetOrigin[i] +
      datasetDelta[i] * (float) hyperslab.getStart()[i];
    slabDelta[i] =  datasetDelta[i] * (float)(hyperslab.getStride()[i]);
  }

  debugObj.popPrefix();
}


void DhH5FieldFile::read(void *ptr, H5::DataType &type) {
  debugObj.pushPrefix("DhH5FieldFile::read");
  H5::DataSpace memspace(ndims, &(hyperslab.getCount().front()));
  dataspace.selectHyperslab(H5S_SELECT_SET,
                            &(hyperslab.getCount().front()),
			    const_cast<hsize_t *>(&(hyperslab.getStart().front())),
                            &(hyperslab.getStride().front()), 
			    &(hyperslab.getBlock().front()));
  debugObj.sendMessage("hyperslab selected");  

  dataset.read(ptr, type, memspace, dataspace);
  debugObj.sendMessage("data read in");  
  
  debugObj.popPrefix();
}


int DhH5FieldFile::getNdims() const {
  return ndims;
}


std::vector< float > DhH5FieldFile::getOrigin() const {
  return slabOrigin;
}


std::vector< float > DhH5FieldFile::getDelta() const {
  return slabDelta;
}


std::vector< hsize_t > DhH5FieldFile::getDims() const {
  return slabDims;
}


H5::DataType DhH5FieldFile::getDataType() const {
  return dataset.getDataType();
}


std::string DhH5FieldFile::getDatasetName() const {
  return datasetName;
}


void DhH5FieldFile::printDebugInfo() {
  debugObj.pushPrefix("DhH5FieldFile::printDebugInfo");

  debugObj.sendMessage("number of dimensions is " + DhToString(ndims));
  debugObj.sendMessage("dimensions = {" + DhPrintVector(datasetDims) + "}");
  debugObj.sendMessage("origin = {" + DhPrintVector(datasetOrigin) + "}");
  debugObj.sendMessage("delta = {" + DhPrintVector(datasetDelta) + "}");

  debugObj.popPrefix();
}
