//------------------------------------------------------------------
//
// File: DhDXH5PtclField.cpp
//
// Purpose: Implementation of the class that handles OpenDX particle
//          fields loaded from HDF5 files.
//
// Version: $Id: DhDXH5PtclField.cpp,v 1.4 2004/08/01 14:59:28 ijs Exp $
//
// dxhdf5 project, University of Colorado
//
//------------------------------------------------------------------

#include "DhDXH5PtclField.h"
#include <algorithm>
#include <limits>

DhDXH5PtclField::DhDXH5PtclField(DhDXDebug &_debugObj) :
  DhDXPtclField(_debugObj), DhH5PtclFile(_debugObj), debugObj(_debugObj),
  limitsFlag(false), strideFlag(false), randomFlag(false),
  randomValue(0), randomDistribution(0.0), strideValue(1), strideCount(1)
{
}


void DhDXH5PtclField::create(const std::string &fileName,
			     const std::string &datasetName)
{
  debugObj.pushPrefix("DhDXH5PtclField::create");

  // open the file
  open(fileName, datasetName);

  // figure out if we have to use float
  H5::FloatType datasetType = getDataType();
  useFloat = (datasetType.getSize() <= sizeof(float));

  ptclLength = getPtclLength();
  positionLength = getNumSpatialDims();
  dataLength = ptclLength - positionLength;

  {
    size_t elementSize = useFloat ? sizeof(float) : sizeof(double);
    if (ptclLength > std::numeric_limits<size_t>::max() / elementSize)
      throw DhDXException(ERROR_DATA_INVALID, "Particle record is too large.");
    positionSize = positionLength * elementSize;
    dataSize = dataLength * elementSize;
  }

  convertConditions();
  if (randomFlag) calculateRandom();
  printDebugInfo();

  // create an OpenDX field
  DhDXPtclField::create(useFloat ? TYPE_FLOAT : TYPE_DOUBLE,
			getNumSpatialDims(), getPtclLength());

  useFloat ? load<float>() : load<double>();

  complete();
  debugObj.popPrefix();
}


template <class T>
void DhDXH5PtclField::load()
{
  debugObj.pushPrefix("DhDXH5PtclField::load");

  const size_t rowSize = static_cast<size_t>(ptclLength) * sizeof(T);
  const size_t targetBytes = 4 * 1024 * 1024;
  const unsigned int blockRows = static_cast<unsigned int>(
    std::max<size_t>(1, std::min<size_t>(DX_PTCL_BLOCK_LENGTH, targetBytes / rowSize)));
  const unsigned int readRows = static_cast<unsigned int>(
    std::max<size_t>(1, std::min<size_t>(HDF5_PTCL_BUFF_LENGTH, targetBytes / rowSize)));
  std::vector<T> HDF5Buffer(static_cast<size_t>(readRows) * ptclLength);
  std::vector<T> positionsBuffer(static_cast<size_t>(blockRows) * positionLength);
  std::vector<T> dataBuffer(static_cast<size_t>(blockRows) * dataLength);
  unsigned int numOfFreeLeft = blockRows;
  T *positionsPtr = &(positionsBuffer.front());
  T *dataPtr = &(dataBuffer.front());
  hsize_t start = 0;

  while(1)
    {
      unsigned int numOfPtcl;
      // load particles to the HDF5 buffer
      numOfPtcl = read(&(HDF5Buffer.front()), (useFloat ? 
					       H5::PredType::NATIVE_FLOAT :
					       H5::PredType::NATIVE_DOUBLE),
		       start, readRows);

      start += numOfPtcl;
      
      // If no particles were loaded, quit the loop.
      if (!numOfPtcl) break;

      const T *current = &(HDF5Buffer.front());      
      while(numOfPtcl)
	{
	  // check if the buffer of selected particles is full
	  if (!numOfFreeLeft)
	    {
	      // it's full, so flush the buffer.
	      addPtcls(blockRows,
		       (Pointer) &(positionsBuffer.front()),
		       (Pointer) &(dataBuffer.front()));
	      
	      numOfFreeLeft = blockRows;
	      positionsPtr = &(positionsBuffer.front());
	      dataPtr = &(dataBuffer.front());
	    }
	  
	  if (satisfies < T >(current))
	    {
	      // copy positions
	      memcpy(positionsPtr, current, positionSize);
	      // copy data
	      memcpy(dataPtr, (current + positionLength), dataSize);
	      
	      positionsPtr += positionLength;
	      dataPtr += dataLength;
	      
	      numOfFreeLeft--;
	    }
	  
	  numOfPtcl--;
	  current += ptclLength;
	}
    }

  // add the selected particles that remained in the buffer
  if (numOfFreeLeft != blockRows)
    addPtcls(blockRows - numOfFreeLeft,
	     (Pointer) &(positionsBuffer.front()),
	     (Pointer) &(dataBuffer.front()));

  debugObj.sendMessage("data loaded successfully");
  debugObj.popPrefix();
}

template<class T>
inline bool DhDXH5PtclField::satisfies(const T *particle)
{
  unsigned int index;
  unsigned int i;

  // select every particle if no selection criteria are given
  if (!(limitsFlag || strideFlag || randomFlag))
    return true;
  
  // keep the counter for the stride selection
  if (strideFlag && !(--strideCount))
    strideCount = strideValue;

  // test for minimum conditions
  if (limitsFlag)
    {
      for (i = minIndexesSize; i--;)
	{
	  index = minIndexes[i];
	  if (((const T *)minValuesPtr)[index] > particle[index])
	    goto stillChance;
	}
      
      // test for maximum conditions
      for (i = maxIndexesSize; i--;)
	{
	  index = maxIndexes[i];
	  if (((const T *)maxValuesPtr)[index] < particle[index])
	    goto stillChance;
	}
      
      return true;
    }

 stillChance:
  // try stride selection
  if (strideFlag && strideCount == strideValue)
    return true;

  // try random selection
  if (randomFlag && randomDistribution(randomEngine))
    return true;

  return false;
}

void DhDXH5PtclField::setXmin(int index, float value)
{
  limitsFlag = true;

  ptclCond condition;
  condition.pos = true;
  condition.min = true;
  condition.index = index;
  condition.value = value;
  conditions.push_back(condition);
}

void DhDXH5PtclField::setXmax(int index, float value)
{
  limitsFlag = true;

  ptclCond condition;
  condition.pos = true;
  condition.min = false;
  condition.index = index;
  condition.value = value;
  conditions.push_back(condition);
}

void DhDXH5PtclField::setUmin(int index, float value)
{
  limitsFlag = true;

  ptclCond condition;
  condition.pos = false;
  condition.min = true;
  condition.index = index;
  condition.value = value;
  conditions.push_back(condition);
}

void DhDXH5PtclField::setUmax(int index, float value)
{
  limitsFlag = true;

  ptclCond condition;
  condition.pos = false;
  condition.min = false;
  condition.index = index;
  condition.value = value;
  conditions.push_back(condition);
}

void DhDXH5PtclField::convertConditions()
{
  minIndexes.resize(0);
  maxIndexes.resize(0);
  fminValues.resize(ptclLength);
  fmaxValues.resize(ptclLength);
  dminValues.resize(ptclLength);
  dmaxValues.resize(ptclLength);
  
  for (std::list< ptclCond >:: const_iterator i = conditions.begin();
       i != conditions.end(); i++)
    {
      unsigned int index;
      
      if ((*i).pos)
	{
	  // checking position index value
	  if ((*i).index >= positionLength)
	    throw DhDXException(ERROR_DATA_INVALID,
				"You try to set a condition for a " + 
				DhToString((*i).index) + " position "
				"component while there are only " +
				DhToString(positionLength) +
				" position components.");

	  index = (*i).index;
	}
      else
	{
	  // checking data index value
	  if ((*i).index >= dataLength)
	    throw DhDXException(ERROR_DATA_INVALID,
				"You try to set a condition for a " + 
				DhToString((*i).index) + " data "
				"component while there are only " +
				DhToString(positionLength) +
				" data components.");

	  index = (*i).index + positionLength;
	}
	  
	// position conditions
	if ((*i).min)
	  {
	    // minimum condition
	    unsigned int size = minIndexes.size();
	    minIndexes.resize(size + 1);
	    minIndexes[size] = index;
	    fminValues[index] = (*i).value;
	    dminValues[index] = (double)((*i).value);
	  }
	else
	  {
	    // maximum condition
	    unsigned int size = maxIndexes.size();
	    maxIndexes.resize(size + 1);
	    maxIndexes[size] = index;
	    fmaxValues[index] = (*i).value;
	    dmaxValues[index] = (double)((*i).value);
	  }
    }

  minIndexesSize = minIndexes.size();
  maxIndexesSize = maxIndexes.size();
  
  if (useFloat)
    {
      minValuesPtr = &(fminValues.front());
      maxValuesPtr = &(fmaxValues.front());
    }
  else
    {
      minValuesPtr = &(dminValues.front());
      maxValuesPtr = &(dmaxValues.front());
    }
}


void DhDXH5PtclField::printDebugInfo()
{
}


void DhDXH5PtclField::setRandom(int _randomValue, unsigned int seed)
{
  if (_randomValue < 0)
    throw DhDXException(ERROR_BAD_PARAMETER, "The random count cannot be negative.");
  randomFlag = true;
  randomEngine.seed(seed);
  randomValue = _randomValue;
}

void DhDXH5PtclField::setStride(int _strideValue)
{
  if (_strideValue < 1 )
    throw DhDXException(ERROR_DATA_INVALID,
			"The 'stride' value cannot be smaller than 1.");


  strideFlag = true;
  strideValue = _strideValue;
}

void DhDXH5PtclField::calculateRandom()
{
  const hsize_t count = DhH5PtclFile::getNparticles();
  const double p = count ? std::min(1.0, static_cast<double>(randomValue) / count) : 0.0;
  randomDistribution = std::bernoulli_distribution(p);
}
