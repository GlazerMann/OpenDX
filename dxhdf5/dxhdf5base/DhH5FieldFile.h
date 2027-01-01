//------------------------------------------------------------------
//
// File: DhH5FieldFile.h
//
// Purpose: Definition of the class for handling an HDF5 file that
//          contains a field based on a uniform grid.
//
// Version: $Id: DhH5FieldFile.h,v 1.4 2003/10/10 05:25:37 ijs Exp $
//
// dxhdf5 project, University of Colorado
//
//------------------------------------------------------------------

#ifndef _DHH5FIELDFILE_H
#define _DHH5FIELDFILE_H

#include "DhOpenDX.h"

#include "DhGeneral.h"
#include "DhH5General.h"
#include "DhDXDebug.h"
#include "DhH5Hyperslab.h"
#include "DhH5Slab.h"
#include "DhDXException.h"

#include <H5Cpp.h>
#include <stdlib.h>
#include <algorithm>

/**
 * The class for handling an HDF5 file that contains a field based on
 * a uniform grid. 
 */
class DhH5FieldFile {

  public:
/**
 * Constructor
 *
 * @param _debugObj the debug object
 */
    DhH5FieldFile(DhDXDebug &_debugObj);

/**
 * Opens a file, and a dataset with the slab conditions.
 */
    void open(const std::string fileName,
	const std::string datasetName = std::string(),
	const DhH5Slab &slab = DhH5Slab());

/**
 * Returns the "origin" attribute of the dataset.
 *
 * @return a vector with the "origin" attribute
 *
 * @return a vector with the "delta" attribute
 */
    std::vector< float > getOrigin() const;

/**
 * Returns the "delta" attribute of the dataset.
 *
 * @return a vector with the "delta" attribute
 */
    std::vector< float > getDelta() const;

/**
 * Returns a vector with sizes of dimensions.
 *
 * @return a vector with the sizes of dimensions
 */
    std::vector< hsize_t > getDims() const;
  
/**
 * Returns the data type of the dataset.
 *
 * @return the data type of the dataset
 */
    H5::DataType getDataType() const;

/**
 * Returns the number of dimensions.
 *
 * @return the number of dimensions
 */
    int getNdims() const;

/**
 * Returns the name of the dataset.
 *
 * @return the name of the dataset
 */
    std::string getDatasetName() const;

/**
 * Reads the data.
 *
 * @param ptr pointer to memory where the data will be loaded
 *
 * @param type the type to which the dataset data will be converted
 * when reading
 */
    void read(void *ptr, H5::DataType &type);
    
/**
 * Prints the debug information.
 */
    void printDebugInfo();
  
  private:

/**
 * Disabled.  Not implemented.
 */
    DhH5FieldFile(const DhH5FieldFile &);

/**
 * Disabled.  Not implemented.
 */
    DhH5FieldFile &operator=(const DhH5FieldFile &);

/**
 * Selects a slab from the dataset.
 */
    void selectSlab();

/**
 * Checks if the field data is of the H5T_FLOAT class
 */
    void check();

/**
 * Opens the file, and gets the dataset and the dataspace.
 */
    void openFile();

/**
 * Gets the file's attributes.
 */
    void getFileAttr();

/**
 * Stores the file name;
 */
    std::string fileName;

/**
 * Stores the dataset name.
 */
    std::string datasetName;

/**
 * Stores the slab.
 */
    DhH5Slab slab;

/**
 * The HDF5 file object.
 */
    H5::H5File file;

/**
 * The HDF5 dataset object.
 */
    H5::DataSet dataset;

/**
 * The HDF5 dataspace object.
 */
    H5::DataSpace dataspace;

/**
 * Stores the hyperslab data for the chosen slab.
 */
    DhH5Hyperslab hyperslab;

/**
 * Stores the number of dimensions of the dataset.
 */
    int ndims;

/**
 * Stores the number of spatial dimensions of the dataset.
 */
    int numSpatialDims;

/**
 * Stores the sizes of dimensions of the dataset.
 */
    std::vector< hsize_t > datasetDims;

/**
 * Stores the original 'origin' attribute
 */
    std::vector< double > datasetOrigin;

/**
 * Stores the original 'delta' attribute
 */
    std::vector< double > datasetDelta;

/**
 * Stores the sizes of dimensions of the slab.
 */
    std::vector< hsize_t > slabDims;

/**
 * Stores the original 'origin' attribute
 */
    std::vector< float > slabOrigin;

/**
 * Stores the original 'delta' attribute
 */
    std::vector< float > slabDelta;

/**
 * Stores the debug object
 */
    DhDXDebug &debugObj;
};

#endif
