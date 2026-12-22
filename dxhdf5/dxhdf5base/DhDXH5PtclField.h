//------------------------------------------------------------------
//
// File: DhDXH5PtclField.h
//
// Purpose: Definition of the class that handles OpenDX particle
//          fields loaded from HDF5 files.
//
// Version: $Id: DhDXH5PtclField.h,v 1.3 2004/08/01 14:59:28 ijs Exp $
//
// dxhdf5 project, University of Colorado
//
//------------------------------------------------------------------

#include "DhDXPtclField.h"
#include "DhH5PtclFile.h"
#include <string.h>
#include <stdlib.h>
#include <random>

/**
 * Data from an HDF5 file are loaded to a buffer which is called here
 * "particle HDF5 buffer".  This definition provides the size of the
 * buffer.  
 */
#define DX_PTCL_BLOCK_LENGTH 10000

/**
 * Sets the size of an intermediate buffer into which particles that
 * satisfy given conditions are copied.  Particles are stored here
 * before they are passed to the OpenDX function DXAddArrayData.
 */
#define HDF5_PTCL_BUFF_LENGTH 10000

/**
 * The class that handles an OpenDX particle field loaded from an HDF5
 * files.  
 */
class DhDXH5PtclField : public DhDXPtclField, public DhH5PtclFile
{
 public:
  /**
   * Creates and empty field with a debug object.
   *
   * @param _debugObj the debug object
   */
  DhDXH5PtclField(DhDXDebug &_debugObj);  

  /**
   * Adds particles to a previously created field and completes the
   * field.
   */
  void create(const std::string &fileName,
	      const std::string &datasetName);

  /**
   * Examines a particle.
   */
  template <class T>
    inline bool satisfies(const T *particle);

  /**
   * Sets a minimum condition on some position coordinate.
   */
  void setXmin(int index, float value);

  /**
   * Sets a maximum condition on some position coordinate.
   */
  void setXmax(int index, float value);

  /**
   * Sets a minimum condition on some velocity coordinate.
   */
  void setUmin(int index, float value);

  /**
   * Sets a maximum condition on some velocity coordinate.
   */
  void setUmax(int index, float value);

  /**
   * Prints debug information.
   */
  void printDebugInfo();

  /**
   * Sets the parameters of random particle selection.
   */
  void setRandom(int _randomValue, unsigned int seed);

  /**
   * Sets the stride.
   */
  void setStride(int);

 private:
  // the structure for conditions
  struct ptclCond
  {
    bool pos;
    bool min;
    unsigned int index;
    float value;
  };

  /**
   * Stores conditions for the selection.
   */
  std::list < ptclCond > conditions;

  /**
   * Loads the data.
   */
  template <class T>
    void load();

  /**
   * Converts conditions from the #conditions list to the vectors
   * #minIndexes, #maxIndexes, #fminValues, #fmaxValues, #dminValues,
   * #dmaxValues.
   */
  void convertConditions();    

  /**
   * Calculates the sampling probability from #randomValue and the
   * number of particles of the dataset.
   */
  void calculateRandom();
    
  /**
   * Stores the length of one particle in elements (not bytes).
   */
  unsigned int ptclLength;
  
  /**
   * Number of Spatial Dimensions.  In other words, it's the length of
   * a position description in elements.
   */
  unsigned int positionLength;

  /**
   * The size in bytes of the position description section of a
   * particle.  
   */
  unsigned int positionSize;

  /**
   * The number of elements that compose the data description.
   */
  unsigned int dataLength;

  /**
   * The size in bytes of the data description section of a particle.  
   */
  unsigned int dataSize;

  /**
   * Stores the debug object
   */
  DhDXDebug &debugObj;

  /**
   * Tells if we are using TYPE_FLOAT or TYPE_DOUBLE.
   */
  bool useFloat;

  /**
   * Number of particles that has been loaded so far.  
   */
  unsigned int numParticles;

  /**
   * If true, limits selection of particles is done.
   */
  bool limitsFlag;

  /**
   * Stores the indexes to the a particle's elements on which there
   * are minimum conditions imposed.
   */
  std::vector < int > minIndexes;

  /**
   * Stores the indexes to the a particle's elements on which there
   * are maximum conditions imposed.
   */
  std::vector < int > maxIndexes;

  /**
   * Stores the values (in the "float" format) of minimal conditions
   * imposed.
   */
  std::vector < float > fminValues;

  /**
   * Stores the values (in the "float" format) of maximal conditions
   * imposed.
   */
  std::vector < float > fmaxValues;

  /**
   * Stores the values (in the "double" format) of minimal conditions
   * imposed.  
   */
  std::vector < double > dminValues;

  /**
   * Stores the values (in the "double" format) of maximal conditions
   * imposed.
   */
  std::vector < double > dmaxValues;

  /**
   * Stores the size of the #minIndexes vector.
   */
  unsigned int minIndexesSize;

  /**
   * Stores the size of the #maxIndexes vector.
   */
  unsigned int maxIndexesSize;

  /**
   * Stores the pointer to either the vector #fminValuesPtr or
   * #dminValuesPtr.  
   */
  void *minValuesPtr;

  /**
   * Stores the pointer to either the vector #fmaxValuesPtr or
   * #dmaxValuesPtr.  
   */
  void *maxValuesPtr;

  /**
   * If true, random selection of particles is done.
   */
  bool randomFlag;

  /**
   * Stores the number "_randomValue" passed to setRandom.
   */
  int randomValue;

  std::mt19937 randomEngine;
  std::bernoulli_distribution randomDistribution;
  
  /**
   * If true, stride selection of particles is done.
   */
  bool strideFlag;

  /**
   * Specifies the value of stride.
   */
  int strideValue;

  /**
   * Keeps count for stride selection.
   */
  int strideCount;
};

