//-----------------------------------------------------------------------------
//
// File: DhH5General.cpp
//
// Purpose: Contains implementation of global functions that 
//          use HDF5.
//
// Version: $Id: DhH5General.cpp,v 1.1 2003/10/06 23:06:44 ijs Exp $
//
// dxhdf5 Project, University of Colorado
//
//-----------------------------------------------------------------------------

#include "DhH5General.h"

std::vector<float> DhH5readFloatVecAttribute(H5::Attribute &attribute) {

  // stores the value of the attribute
  std::vector<float> buffer;

  H5::DataSpace attrSpace = attribute.getSpace();

  // we need a vector, not an array
  int ndims = attrSpace.getSimpleExtentNdims();
  if(ndims != 1) throw DhBasicException(DHH5GENERAL_NOT_VECTOR);  

  // the size of the vector attribute
  hsize_t length;
  attrSpace.getSimpleExtentDims(&length);
  buffer.resize(length);

  // the class of the data type must be H5T_FLOAT
  H5::DataType attrDatatype = attribute.getDataType();
  if(attrDatatype.getClass() != H5T_FLOAT)
    throw DhBasicException(DHH5GENERAL_NOTFLOAT_CLASS);

  if (!buffer.empty()) attribute.read(H5::PredType::NATIVE_FLOAT, buffer.data());
  
  return buffer;
}

// ****************************************************************

herr_t DhH5processDataset (hid_t group,
			 const char *objectName,
			 void *_sList)
{
  H5G_stat_t objectInfo;
  std::list < std::string > *sList = (std::list < std::string > *) _sList;

  // we look for datasets only
  if (H5Gget_objinfo (group, objectName, 0, &objectInfo) < 0)
    return -1;

  if (objectInfo.type != H5G_DATASET)
    return 0;

  // push the name of the dataset to the list
  sList->push_back(std::string(objectName));

  return 0;
}

std::string DhH5GetDefaultDatasetName(H5::H5File &file)
{
  std::list < std::string > s_list;

  file.iterateElems("/", NULL, DhH5processDataset, (void *) &s_list);
  
  if (s_list.empty())
    throw DhBasicException(DHH5GENERAL_NO_DATASETS);

  if (s_list.size() > 1)
    throw DhBasicException(DHH5GENERAL_TOOMANY_DATASETS);
  
  return s_list.front();
}
