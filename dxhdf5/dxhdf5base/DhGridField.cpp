//------------------------------------------------------------------
//
// File: DhGridField.cpp
//
// Purpose: Implementation of the DhGridField class
//
// Version: $Id: DhGridField.cpp,v 1.2 2003/10/08 04:49:46 ijs Exp $
//
// dxhdf5 project, University of Colorado
//
//------------------------------------------------------------------

#include "DhGridField.h"
#include <cstddef>
#include <limits>
#include <memory>
#include <type_traits>

namespace {
struct DeleteDX { void operator()(Array array) const { if (array) DXDelete((Object) array); } };
using ArrayOwner = std::unique_ptr<typename std::remove_pointer<Array>::type, DeleteDX>;
}

DhGridField::DhGridField(DhDXDebug &_debugObj) : 
  DhField(_debugObj), debugObj(_debugObj), computed(false), created(false) {}


void DhGridField::create(Type _type, Category _category,
			 int _element_rank, int *_shape,
			 const std::vector < unsigned int > &_dims,
			 const std::vector< float > &_origin, 
			 const std::vector< float > &_delta) {

  debugObj.pushPrefix("DhGridField::create");

  // save the arguments
  type = _type;
  category = _category;
  element_rank = _element_rank;
  shape = _shape;
  dims = _dims;
  origin = _origin;
  delta = _delta;
  
  // Verify the parameters of the field.
  verifyArgs();

  // Vompute other member variables of the field.  CAREFUL!  The only
  // member function which can be called before this one is
  // "varifyArgs".
  compute();

  // print information on the field
  printDebugInfo();
  
  // create the field
  createData();
  createConnections();
  createPositions();
  // set the created flag
  created = true;
  debugObj.popPrefix();
}


void *DhGridField::getData() {
  assert(created);

  Array array = (Array) DXGetComponentValue(field, "data");
  return (void *) DXGetArrayData(array);
}


void DhGridField::printDebugInfo() {
  assert(computed);

  debugObj.pushPrefix("DhGridField::printDebugInfo");

  debugObj.sendMessage("data is of OpenDX type " + 
		       std::string(type == TYPE_DOUBLE ?  
				   "TYPE_DOUBLE" : "TYPE_FLOAT" ));
  debugObj.sendMessage("rank = " + DhToString(rank) + ".");
  debugObj.sendMessage("dimensions = {" + 
		       DhPrintVector(openDXDims) + "}");
  debugObj.sendMessage("origin = {" + 
		       DhPrintVector(openDXOrigin) + "}");
  debugObj.sendMessage("delta = {" + 
		       DhPrintVector(delta) + "}");
  debugObj.sendMessage("OpenDX delta = {" +
		       DhPrintVector(openDXDelta) + "}");

  debugObj.popPrefix();
}


void DhGridField::verifyArgs() {
  debugObj.pushPrefix("DhGridField::verifyArgs");

  // The rank of the field cannot be zero.
  unsigned int tmpRank = dims.size();
  if(!tmpRank)
    throw DhDXException(ERROR_INTERNAL,
			"DhGridField::verifyArgs(): "
			"size of 'dims' is zero.");
  debugObj.sendMessage("tmpRank = " + DhToString(tmpRank));
  
  // Checking if the size of "origin" is correct.
  // It must equal to field's rank.
  if(origin.size() != tmpRank)
    throw DhDXException(ERROR_INTERNAL,
			"DhGridField::verifyArgs: sizes of 'dims' "
			"and 'origin' are not equal.");
  debugObj.sendMessage("origin verified");

  // Checking whether the size of "delta" is correct.
  // It must equal to field's rank.
  if(delta.size() != tmpRank)
    throw DhDXException(ERROR_INTERNAL,
			"DhGridField::verifyArgs: sizes of 'dims' "
			"and 'delta' are not equal.");
  debugObj.sendMessage("delta verified.");

  // Make sure that there is no dimension of size zero.
  for (std::vector<unsigned int>::iterator i = dims.begin();
       i != dims.end(); ++i)
    if((*i) == 0)
      throw DhDXException(ERROR_INTERNAL,
			  "DhGridField::verifyArgs: there is a "
			  "dimension with a zero size.");

  debugObj.popPrefix();
}


void DhGridField::compute() {
  // getting rank and sizes of dimensions
  rank = dims.size();
  
  openDXDims.resize(rank);
  for(int i = rank; i--;)
    openDXDims[i] = (int) dims[i];

  // getting the origin to be passed to OpenDX
  openDXOrigin = origin;

  // getting the delta to be passed to OpenDX
  const std::size_t deltaRank = dims.size();
  if (deltaRank > openDXDelta.max_size() / deltaRank)
    throw DhDXException(ERROR_DATA_INVALID, "Grid delta matrix exceeds the OpenDX limit.");
  openDXDelta.assign(deltaRank * deltaRank, 0.0f);
  for(std::size_t i = 0; i < deltaRank; ++i)
    openDXDelta[i * deltaRank + i] = delta[i];

  // figure out the number of positions of the grid
  npoints = 1;
  const unsigned int limit = std::numeric_limits<int>::max();
  for (int i = rank; i--;) {
    if (dims[i] > limit / npoints)
      throw DhDXException(ERROR_DATA_INVALID, "Grid point count exceeds the OpenDX limit.");
    npoints *= dims[i];
  }

  // set the "computed" flag
  computed = true;
}


void DhGridField::createData() {
  assert(computed);

  debugObj.pushPrefix("DhGridField::createData");
  
  Array array = DXNewArrayV(type, category, element_rank, shape);
  ArrayOwner owner(array);
  if(array == NULL)
    throw DhDXException(ERROR_INTERNAL, 
			"Unable to create a new DX array.");

  debugObj.sendMessage("empty array for 'data' component created");
  
  if(DXSetStringAttribute((Object)array, "dep", "positions") == NULL)
    throw DhDXException(ERROR_INTERNAL, 
			"Unable to set the 'dep' attribute of the 'data'" 
			"component to the value of 'positions'.");
  debugObj.sendMessage("added the 'dep' attribute to the 'data' "
		       "component");

  // allocate data for the array
  if(DXAddArrayData(array, 0, npoints, NULL) == NULL)
    throw DhDXException(ERROR_INTERNAL, 
			"Unable to allocate memory for a DX array.");
  debugObj.sendMessage("memory allocated");
  
  // setting up data component
  if(!DXSetComponentValue(field, "data", (Object) array))
    throw DhDXException(ERROR_INTERNAL,
			"Unable to set the data component of the field.");
  owner.release();
  debugObj.sendMessage("data added");

  debugObj.popPrefix();
}


void DhGridField::createConnections() {
  assert(computed);

  debugObj.pushPrefix("DhGridField::createConnections");

  // create the connections component
  Array gridConnections = DXMakeGridConnectionsV(rank, &(openDXDims.front()));
  ArrayOwner owner(gridConnections);
  if (gridConnections == NULL) 
    throw DhDXException(ERROR_INTERNAL,
			"Unable to create an array of grid connections.");
  debugObj.sendMessage("array created");

  // try to add the grid connections to the field
  if(DXSetComponentValue(field, "connections",
			 (Object) gridConnections) == NULL)
    throw DhDXException(ERROR_INTERNAL,
			"Unable to set the 'connections' "
			"component of the field.");

  owner.release();
  debugObj.sendMessage("grid connections added");

  debugObj.popPrefix();
}


void DhGridField::createPositions() {  
  assert(computed);

  debugObj.pushPrefix("DhGridField::createPositions");
  
  // create grid positions
  Array gridPositions = DXMakeGridPositionsV(openDXOrigin.size(),
					     &(openDXDims.front()), 
					     &(openDXOrigin.front()), 
					     &(openDXDelta.front()));
  ArrayOwner owner(gridPositions);
  if(gridPositions == NULL)
    throw DhDXException(ERROR_INTERNAL,
			"Unable to create an array of grid positions.");

  debugObj.sendMessage("created an array of grid positions");
 
  if(!DXSetComponentValue (field, "positions", (Object) gridPositions))
    throw DhDXException(ERROR_INTERNAL, "Unable to set the grid positions "
			"component of the field.");
  
  owner.release();
  debugObj.sendMessage("added the array of grid positions to the field");

  debugObj.popPrefix();
}

