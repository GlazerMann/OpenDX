//------------------------------------------------------------------
//
// File: DhH5Slab.cpp
//
// Purpose: Implementation file of the DhH5Slab class
//
// Version: $Id: DhH5Slab.cpp,v 1.1 2003/10/06 23:06:44 ijs Exp $
//
// dxhdf5 project, University of Colorado
//
//------------------------------------------------------------------

#include "DhH5Slab.h"


DhH5Slab::DhH5Slab() : ndims(0) {
  
  workNdims();
  validate();
}


DhH5Slab::DhH5Slab(const std::vector < hssize_t > &_lowerCorner,
		   const std::vector < hsize_t > &_thickness,
		   const std::vector < hsize_t > &_stride) : ndims(0) {
  
  set(_lowerCorner, _thickness, _stride);
  
  workNdims();
  validate();
}


void DhH5Slab::set(const std::vector < hssize_t > &_lowerCorner,
		   const std::vector < hsize_t > &_thickness,
		   const std::vector < hsize_t > &_stride) {
  
  lowerCorner = _lowerCorner;
  thickness = _thickness;
  stride = _stride;
  
  workNdims();
  validate();
}


std::vector < hssize_t > DhH5Slab::getLowerCorner() const
{
  return lowerCorner;
}


std::vector < hsize_t > DhH5Slab::getThickness() const
{
  return thickness;
}


std::vector < hsize_t > DhH5Slab::getStride() const
{
  return stride;
}


int DhH5Slab::getNdims() const
{
  return ndims;
}


void DhH5Slab::workNdims()
{
  ndims = 0;

  // Make sure that the length of the three vectors is equal. 
  // If (ndims == 0), than there are no values in the vectors.
  for (int i = 0 ; i <= 2; i++)
    {
      unsigned int length;
      
      switch(i)
	{
	case 0: { length = lowerCorner.size(); break; }
	case 1: { length = thickness.size(); break; }
	case 2: { length = stride.size(); break; }
	}

      if (!ndims)
        ndims = length;
      
     if (length && length != (unsigned int) ndims)
        throw DhBasicException(DHH5SLAB_NE_NDIMS);
    }
}


void DhH5Slab::validate() const
{
  // Check if the "lower corner" does not have negative values.  If it
  // does, throw an exception.
  for (std::vector< hssize_t >::const_iterator j = lowerCorner.begin();
       j != lowerCorner.end(); j++)
    if ( *j < 0)
      throw DhBasicException(DHH5SLAB_NEGATIVE_VALUE, 0);

  // A supplied thickness must select at least one point.
  for (std::vector< hsize_t >::const_iterator j = thickness.begin();
       j != thickness.end(); j++)
    if (*j == 0)
      throw DhBasicException(DHH5SLAB_NONPOSITIVE_VALUE, 1);

  // Make sure the "stride" has only positive values.  If it has not,
  // throw an exception.
  for (std::vector< hsize_t >::const_iterator j = stride.begin();
       j != stride.end(); j++)
    if ( *j < 1)
      throw DhBasicException(DHH5SLAB_NONPOSITIVE_VALUE, 2);
}

