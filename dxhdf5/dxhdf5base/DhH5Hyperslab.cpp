//------------------------------------------------------------------
//
// File: DhH5Hyperslab.h
//
// Purpose: Implementation file of the DhH5Hyperslab class
//
// Version: $Id: DhH5Hyperslab.cpp,v 1.2 2006/11/11 18:53:41 ijs Exp $
//
// dxhdf5 project, University of Colorado
//
//------------------------------------------------------------------

#include "DhH5Hyperslab.h"
#include <limits>
#include <stdexcept>

DhH5Hyperslab::DhH5Hyperslab() : ndims(0) {}

DhH5Hyperslab::DhH5Hyperslab(const DhH5Slab &slab,
			     const std::vector < hsize_t > &_dims) {
  set(slab, _dims);
}

void DhH5Hyperslab::set(const DhH5Slab &slab,
			const std::vector < hsize_t > &_dims) {

  // Get parameters
  dims = _dims;
  lowerCorner = slab.getLowerCorner();
  thickness = slab.getThickness();
  slabStride = slab.getStride();

  // check if the rank of the slab and the size of the 'dims' vector
  // is the same
  if (slab.getNdims() && (unsigned int) slab.getNdims() != dims.size())
    {
      std::vector < int > parameters(2);
      parameters[0] = (int) slab.getNdims();
      parameters[1] = (int) dims.size();
	
      throw DhBasicException(DHH5HYPERSLAB_NE_NDIMS, parameters);
    }

  // assign the number of dimensions of the hyperslab and resize the
  // four vectors of the hyperslab
  ndims = dims.size();
  start.resize(ndims);
  stride.resize(ndims);
  count.resize(ndims);
  block.resize(ndims);

  ascribeDefault();
  checkSlab();
  convert();
}


void DhH5Hyperslab::ascribeDefault()
{
  // if no values were given for lower corner, ascribe 0's
  if (lowerCorner.empty())
    lowerCorner = std::vector < hssize_t > (ndims, 0);

  // if no values were given for thickness, ascribe the highest
  // possible values
  if (thickness.empty())
    {
      thickness.resize(ndims);
      for (unsigned int i = 0; i < (unsigned int) ndims; i++)
	thickness[i] = dims[i] - lowerCorner[i];
    }

  // if no values were given for stride, ascribe 1's
  if (slabStride.empty())
    slabStride = std::vector < hsize_t > (ndims, 1);
}

void DhH5Hyperslab::checkSlab() const
{
  // We do not need to check the stride table, because 
  // this is checked in the DhH5Slab class.

  // checking the values in the 'lower_corner' table
  for(unsigned int i = 0; i < (unsigned int) ndims; i++)
    if (lowerCorner[i] >= (hssize_t) dims[i])
      {
	std::vector < int > parameters(3);

	// we say there was a problem with lower corner
	parameters[0] = 0;
	// we say this value is incorrect
	parameters[1] = lowerCorner[i];
	// we say this value is the maximum
	parameters[2] = dims[i];

	throw DhBasicException(DHH5HYPERSLAB_TOOBIG_VALUE, parameters);
      }
  
  // checking the values in the 'thickness' table
  for(unsigned int i = 0; i < (unsigned int) ndims; i++)
    if (!thickness[i] || thickness[i] > dims[i] - lowerCorner[i])
      {
	std::vector < int > parameters(3);

	// we say there was a problem with thickness
	parameters[0] = 1;
	// we say this value is incorrect
	parameters[1] = thickness[i];
	// we say this value is the maximum
	parameters[2] = (dims[i] - lowerCorner[i]);

	throw DhBasicException(DHH5HYPERSLAB_TOOBIG_VALUE, parameters);
      }
}


void DhH5Hyperslab::convert()
{  
  // convert the values from the slab to the hyperslab
  for (unsigned int i = 0; i < (unsigned int) ndims; i++)
    {
      start[i] = lowerCorner[i];
      stride[i] = slabStride[i];
      count[i] = 1 + (thickness[i] - 1) / slabStride[i];
      block[i] = 1;
    }
}


std::vector < hsize_t > DhH5Hyperslab::getStart() const
{
  return start;
}

std::vector < hsize_t > DhH5Hyperslab::getStride() const
{
  return stride;
}

std::vector < hsize_t > DhH5Hyperslab::getCount() const
{
  return count;
}

std::vector < hsize_t > DhH5Hyperslab::getBlock() const
{
  return block;
}

int DhH5Hyperslab::getNdims() const
{
  return ndims;
}

std::string DhH5Hyperslab::printStart() const
{
  return "'start'={" + DhPrintVector(start) + "}";
}

std::string DhH5Hyperslab::printStride() const
{
  return "'stride'={" + DhPrintVector(stride) + "}";
}

std::string DhH5Hyperslab::printCount() const
{
  return "'count'={" + DhPrintVector(count) + "}";
}

std::string DhH5Hyperslab::printBlock() const
{
  return "'block'={" + DhPrintVector(block) + "}";
}

hssize_t DhH5Hyperslab::getNpoints()
{
  workNpoints();
  return npoints;
}

void DhH5Hyperslab::workNpoints()
{
  npoints = 1;

  for (unsigned int i = ndims; i--;) {
    const hsize_t limit = std::numeric_limits<hssize_t>::max();
    if (count[i] > limit / block[i] ||
        static_cast<hsize_t>(npoints) > limit / (count[i] * block[i]))
      throw std::overflow_error("HDF5 hyperslab point count is too large");
    npoints *= count[i] * block[i];
  }
}
