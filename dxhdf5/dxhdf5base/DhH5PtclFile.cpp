//------------------------------------------------------------------
//
// File: DhH5PtclFile.cpp
//
// Purpose: Implementation of the class for handling an HDF5 file that
//          contains particle description.
//
// Version: $Id: DhH5PtclFile.cpp,v 1.8 2006/11/11 18:53:41 ijs Exp $
//
// dxhdf5 project, University of Colorado
//
//------------------------------------------------------------------

#include "DhH5PtclFile.h"
#include <limits>

DhH5PtclFile::DhH5PtclFile(DhDXDebug &_debugObj) :
  debugObj(_debugObj), numSpatialDims(-1) {}


void DhH5PtclFile::open(const std::string _fileName,
			 const std::string _datasetName)
{
  debugObj.pushPrefix("DhH5PtclFile::open");

  // write the parameters
  fileName = _fileName;
  datasetName = _datasetName; 
  
  openFile();
  getFileAttr();
  check();
  printDebugInfo();

  debugObj.popPrefix();
}


void DhH5PtclFile::openFile()
{
  debugObj.pushPrefix("DhH5PtclFile::openFile");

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
			"cannot open file '" + fileName + "'");
  }

  debugObj.sendMessage("file '" + fileName + "' opened");

  // check if there is the name of the dataset given
  if (datasetName.empty())
    {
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

  debugObj.sendMessage("opened the dataset '" + datasetName + "'");
  dataspace = dataset.getSpace();
  debugObj.sendMessage("got the dataset's dataspace");

  debugObj.popPrefix();
}


void DhH5PtclFile::getFileAttr()
{
  debugObj.pushPrefix("DhH5PtclFile::getFileAttr");

  // get the number of dimensions of the dataset
  ndims = dataspace.getSimpleExtentNdims();
  if (dataspace.getSimpleExtentType() != H5S_SIMPLE || ndims != 2)
    throw DhDXException(ERROR_DATA_INVALID, "Particle datasets must be two-dimensional.");

  // get sizes of dimensions
  dims.resize(ndims);  
  dataspace.getSimpleExtentDims(dims.data());
  if (dims[1] < 2 || dims[1] > static_cast<hsize_t>(std::numeric_limits<int>::max()))
    throw DhDXException(ERROR_DATA_INVALID, "Invalid particle record width.");

  // read the "numSpatialDims" attribute
  try {
    debugObj.sendMessage("trying to get attribute 'numSpatialDims'");    
    H5::Attribute attr = dataset.openAttribute("numSpatialDims");
    debugObj.sendMessage("got attribute 'numSpatialDims'");    
    H5::DataSpace attrSpace = attr.getSpace();

    // we need a scalar
    int attrNdims = attrSpace.getSimpleExtentNdims();
    if (attrNdims != 0 || attrSpace.getSimpleExtentType() != H5S_SCALAR)
      throw DhDXException(ERROR_DATA_INVALID,
			  "The attribute 'numSpatialDim' is not "
			  "a scalar.");

    // the class of the data type must be H5T_INTEGER
    H5::DataType attrDatatype = attr.getDataType();
    if (attrDatatype.getClass() != H5T_INTEGER)
      throw DhDXException(ERROR_DATA_INVALID,
			  "The attribute 'numSpatialDim' must be "
			  "of the class H5T_INTEGER");

    attr.read(H5::PredType::NATIVE_INT, &numSpatialDims);
  }
  catch(H5::AttributeIException &) {
    if (H5Aexists(dataset.getId(), "numSpatialDims") != 0)
      throw;
    debugObj.sendWarning("cannot open attribute 'numSpatialDims'");
    
    if (dims[1] >= 4)
      numSpatialDims = dims[1] - 3;
    else
      numSpatialDims = dims[1];
    
    debugObj.sendWarning("value of 'numSpatialDims' not defined, "
			 "defaulting to " + DhToString(numSpatialDims));
  }
  
  if (numSpatialDims <= 0 || static_cast<hsize_t>(numSpatialDims) >= dims[1])
    throw DhDXException(ERROR_DATA_INVALID, "Particle records require coordinates and at least one data component.");

  debugObj.popPrefix();
}


void DhH5PtclFile::check()
{
  debugObj.pushPrefix("DhH5PtclFile::check");

  // make sure the number of dimensions of the dataset is 2
  if (ndims != 2)
    throw DhDXException(ERROR_DATA_INVALID,
			"The number of dimensions of the dataset "
			"must be two.");

  // make sure the data type is of class "H5T_FLOAT"
  H5T_class_t typeClass = dataset.getTypeClass(); 
  if (typeClass != H5T_FLOAT)
    throw DhDXException(ERROR_DATA_INVALID,
			"The dataset's type class has "
			"to be H5T_FLOAT.");

  debugObj.sendMessage("the dataset's type class is H5T_FLOAT");

  debugObj.popPrefix();
}


unsigned int DhH5PtclFile::read(void *ptr, H5::FloatType type, 
				hsize_t begin, hsize_t length)
{
  if ((hsize_t)begin >= (dims[0]))
    return 0;

  if (dims[0] < (hsize_t)begin + length)
    length = dims[0] - begin;

  if (length)
    {
      static hsize_t start[2];
      static hsize_t block[2];
      static hsize_t count[] = {1, 1};

      start[0] = begin;
      start[1] = 0;
      block[0] = length;
      block[1] = dims[1];
      
      H5::DataSpace memspace(2, block);
      
      dataspace.selectHyperslab(H5S_SELECT_SET,
				count, start, NULL, block);
      
      dataset.read(ptr, type, memspace, dataspace);
    }
  
  return length;
}

 
H5::FloatType DhH5PtclFile::getDataType() const
{
  return dataset.getFloatType();
}


std::string DhH5PtclFile::getDatasetName() const
{
  return datasetName;
}


int DhH5PtclFile::getPtclLength() const
{
  return dims[1];
}


int DhH5PtclFile::getNumSpatialDims() const
{
  return numSpatialDims;
}


void DhH5PtclFile::printDebugInfo()
{
  debugObj.pushPrefix("DhH5PtclFile::printDebugInfo");

  debugObj.sendMessage("there are " + DhToString(dims[0]) + 
		       " particles in the file's dataset");
  
  debugObj.sendMessage("each particle is composed of " + 
		       DhToString(dims[1]) + " elements");
  
  debugObj.sendMessage("each particle has a position in " +
		       DhToString(numSpatialDims) + "-D");

  debugObj.sendMessage("each particle has " + 
		       DhToString(dims[1] - numSpatialDims) + 
		       " element(s) as data");

  debugObj.popPrefix();
}


hsize_t DhH5PtclFile::getNparticles()
{
  return dims[0];
}
