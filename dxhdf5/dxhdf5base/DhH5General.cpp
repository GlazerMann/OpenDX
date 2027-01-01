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

std::vector<double> DhH5readFloatVecAttribute(H5::Attribute &attribute) {

  // stores the value of the attribute
  std::vector<double> buffer;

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

  if (!buffer.empty()) attribute.read(H5::PredType::NATIVE_DOUBLE, buffer.data());
  
  return buffer;
}

// ****************************************************************

std::string DhH5GetDefaultDatasetName(H5::H5File &file)
{
  H5::Group root = file.openGroup("/");
  H5G_info_t groupInfo;
  if (H5Gget_info(root.getId(), &groupInfo) < 0)
    throw H5::GroupIException("DhH5GetDefaultDatasetName", "Cannot inspect root group");
  std::string selected;
  for (hsize_t i = 0; i < groupInfo.nlinks; ++i) {
    const std::string name = root.getObjnameByIdx(i);
#if H5_VERSION_GE(1, 12, 0)
    H5L_info2_t linkInfo;
    if (H5Lget_info2(root.getId(), name.c_str(), &linkInfo, H5P_DEFAULT) < 0)
#else
    H5L_info_t linkInfo;
    if (H5Lget_info(root.getId(), name.c_str(), &linkInfo, H5P_DEFAULT) < 0)
#endif
      throw H5::GroupIException("DhH5GetDefaultDatasetName", "Cannot inspect root link");
    // As previously, do not select a soft or external link implicitly.
    if (linkInfo.type != H5L_TYPE_HARD)
      continue;
#if H5_VERSION_GE(1, 12, 0)
    H5O_info2_t info;
    if (H5Oget_info_by_name3(root.getId(), name.c_str(), &info, H5O_INFO_BASIC, H5P_DEFAULT) < 0)
#else
    H5O_info_t info;
    if (H5Oget_info_by_name(root.getId(), name.c_str(), &info, H5P_DEFAULT) < 0)
#endif
      throw H5::GroupIException("DhH5GetDefaultDatasetName", "Cannot inspect root object");
    if (info.type != H5O_TYPE_DATASET)
      continue;
    if (!selected.empty())
      throw DhBasicException(DHH5GENERAL_TOOMANY_DATASETS);
    selected = name;
  }
  if (selected.empty())
    throw DhBasicException(DHH5GENERAL_NO_DATASETS);
  return selected;
}
