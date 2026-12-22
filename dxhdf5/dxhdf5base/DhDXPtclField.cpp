//------------------------------------------------------------------
//
// File: DhDXPtclField.cpp
//
// Purpose: Implementation of the DhDXPtclField class.
//
// Version: $Id: DhDXPtclField.cpp,v 1.3 2003/10/09 01:02:37 ijs Exp $
//
// dxhdf5 project, University of Colorado
//
//------------------------------------------------------------------

#include "DhDXPtclField.h"
#include <limits>

DhDXPtclField::DhDXPtclField(DhDXDebug &_debugObj) : 
  DhField(_debugObj), type(TYPE_FLOAT), nparticles(0), ptclLength(0),
  positionLength(0), dataLength(0), positionsArray(NULL), dataArray(NULL),
  debugObj(_debugObj)
{
}


DhDXPtclField::~DhDXPtclField()
{
  if (positionsArray)
    {
      DXDelete((Object) positionsArray);
      debugObj.sendMessage("deleted the array of positions");
    }
  
  if (dataArray)
    {
      DXDelete((Object) dataArray);
      debugObj.sendMessage("deleted the array of data");
    }  
}


void DhDXPtclField::create(Type _type, 
			   unsigned int _numSpatialDims,
			   unsigned int _ptclLength) {
  debugObj.pushPrefix("DhDXPtclField::create");

  // save the arguments
  type = _type;
  ptclLength = _ptclLength;
  positionLength = _numSpatialDims;
  dataLength = ptclLength - positionLength;

  // verify the parameters of the field
  verifyArgs();
  // print information on the field
  printDebugInfo();

  // create the field
  createPositions();
  createData();

  debugObj.popPrefix();
}


void DhDXPtclField::verifyArgs()
{
  if (!ptclLength)
    throw DhDXException(ERROR_DATA_INVALID,
			"Length of a particle cannot be zero.");

  if (!positionLength)
    throw DhDXException(ERROR_DATA_INVALID,
			"Number of coordinates of a particle "
			"cannot be zero.");

  if (ptclLength < positionLength)
    throw DhDXException(ERROR_INTERNAL,
			"DhDXPtclField::create: wrong arguments: "
			"ptclLength < numSpatialDim.");
}


void DhDXPtclField::createData()
{
  debugObj.pushPrefix("DhDXPtclField::createData");

  // create an array
  dataArray = DXNewArray(type, CATEGORY_REAL, 1, dataLength);
  
  if (dataArray == NULL)
    throw DhDXException(DXGetError(),
			"Unable to create a new DX array.");
  
  debugObj.sendMessage("created an empty array for field's data");

  if (DXSetStringAttribute((Object) dataArray,
			   "dep", "positions") == NULL)
    throw DhDXException(DXGetError(),
			"Unable to set the 'dep' attribute of the "
			"'data' component to the value of 'positions'.");

  debugObj.sendMessage("set the 'dep' attribute of the data array "
		       "to the value of 'positions'");

  debugObj.popPrefix();
}


void DhDXPtclField::createPositions() {  
  debugObj.pushPrefix("DhDXPtclField::createPositions");
  
  // create an array
  positionsArray = DXNewArray(type, CATEGORY_REAL, 1, positionLength);

  if (positionsArray == NULL)
    throw DhDXException(DXGetError(),
			"Unable to create a new DX array.");

  debugObj.sendMessage("created an empty array for field's positions");

  debugObj.popPrefix();
}


void DhDXPtclField::addPtcls(unsigned int number,
			     Pointer positions,
			     Pointer data)
{
  debugObj.pushPrefix("DhDXPtclField::addPtcls");

  if (number > static_cast<unsigned int>(std::numeric_limits<int>::max()) - nparticles)
    throw DhDXException(ERROR_DATA_INVALID, "Selected particle count exceeds the OpenDX limit.");

  // add positions
  if (DXAddArrayData(positionsArray, nparticles, 
		     number, positions) == NULL)
    throw DhDXException(DXGetError(),
			"Unable to add particle positions.");

  // add data
  if (DXAddArrayData(dataArray, nparticles, 
		     number, data) == NULL)
    throw DhDXException(DXGetError(),
			"Unable to add particle data.");

  nparticles += number;

  debugObj.popPrefix();
}


void DhDXPtclField::complete()
{
  debugObj.pushPrefix("DhDXPtclField::complete");
  // setting up the positions component of the field
  if (!DXSetComponentValue(getField(), "positions",
			   (Object) positionsArray))
    throw DhDXException(ERROR_INTERNAL,
			"Unable to set the positions "
			"component of the field.");
  positionsArray = NULL;
  
  debugObj.sendMessage("added the array of positions to the field");

  // setting up the data component of the field
  if (!DXSetComponentValue(getField(), "data", 
			   (Object) dataArray))
    throw DhDXException(ERROR_INTERNAL,
			"Unable to set the data component of the field.");
  dataArray = NULL;

  debugObj.sendMessage("added data to the field");

  DhField::complete();

  debugObj.popPrefix();
}


void DhDXPtclField::printDebugInfo()
{
  debugObj.pushPrefix("DhDXPtclField::printDebugInfo");

  debugObj.sendMessage("the field's data are of the " + 
		       std::string( type == TYPE_FLOAT ? 
				    "TYPE_FLOAT" : "TYPE_DOUBLE" ) +
		       " type");
  
  debugObj.sendMessage("every field's particle have a " + 
		       DhToString(positionLength) + "-D position"); 

  debugObj.sendMessage("every field's particle have " +
		       DhToString(dataLength) + " elements of data");

  debugObj.popPrefix();
}

unsigned int DhDXPtclField::getNparticles()
{
  return nparticles;
}
