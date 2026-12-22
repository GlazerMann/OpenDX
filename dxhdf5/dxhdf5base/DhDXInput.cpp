//------------------------------------------------------------------
//
// File: DhDXInput.cpp
//
// Purpose: Sources for implementation of input methods
//
// Version: $Id: DhDXInput.cpp,v 1.1 2003/10/13 23:38:57 cary Exp $
//
// dxhdf5 project, University of Colorado
//
//------------------------------------------------------------------

#define _DHDXINPUT_CPP

#include "DhOpenDX.h"
#include "DhDXGeneral.h"
#include "DhDXException.h"
#include "DhDXInput.h"
#include "DhGeneral.h"

#include <string>
#include <vector>
#include <sstream>

//------------------------------------------------------------------
// Section of member functions for the 'int' type
//------------------------------------------------------------------

// constructor for the integer input
template<>
DhDXInput< int >::DhDXInput(const char *_name, int _index, Object *in) {


  name = _name;
  index = _index;

  null = (in[index] == NULL);
// This is the default value if the parameter is left blank.
  value = 0;

  if (!null && (DXExtractInteger(in[index], &value) == NULL))
    throw DhDXException(ERROR_BAD_PARAMETER, "Input '" + name +
			"' must be null or an integer.");
}

// print the input to a string
template<>
std::string DhDXInput< int >::print() {

  std::ostringstream toPrint;
  toPrint << "'" << name.c_str() << "'=";
  if (null) toPrint << "(null)";
  else toPrint << value;
  return toPrint.str();

}

//------------------------------------------------------------------
// Section of member functions for the 'float' type
//------------------------------------------------------------------

// constructor for the float input
template<>
DhDXInput< float >::DhDXInput(const char *_name, int _index, Object *in) {


  name = _name;
  index = _index;

  null = (in[index] == NULL);
// This is the default value if the parameter is left blank.
  value = 0;

  if (!null && (DXExtractFloat(in[index], &value) == NULL))
    throw DhDXException(ERROR_BAD_PARAMETER, "Input '" + name +
			"' must be null or a float.");
}

// print the input to a string
template<>
std::string DhDXInput< float >::print() {

  std::ostringstream toPrint;

  toPrint << "'" << name.c_str() << "'=";

  if (null)
    toPrint << "(null)";
  else
    toPrint << value;

  return toPrint.str();
}

//------------------------------------------------------------------
// Section of member functions for the 'vector< int >' type
//------------------------------------------------------------------

// constructor for the input of the type 'list of integers'
template<>
DhDXInput< std::vector < int > >::DhDXInput(const char *_name,
					    int _index, Object *in) {  

  name = _name;  
  index = _index;

  null = (in[index] == NULL);

  if (!null)    
    {
      if (DXGetObjectClass( in[index] ) == CLASS_ARRAY)
	{
	  Type type;
	  Array array = (Array) in[index];
	  int n_elem;
          int rank;
          Category category;

          if (!DXGetArrayInfo(array, &n_elem, &type, &category, &rank, NULL))
            throw DhDXException(ERROR_BAD_PARAMETER, "Unable to inspect integer-list input.");

	  // if the array has integers, then finaly copy them
	  if (type == TYPE_INT && category == CATEGORY_REAL && rank == 0)
	    {
	      int *data;
	      data = (int *)DXGetArrayData(array);
              if (n_elem && !data)
                throw DhDXException(ERROR_BAD_PARAMETER, "Unable to read integer-list input.");
	      value.resize(n_elem);
	      for (;n_elem--;)
		value[n_elem] = data[n_elem];

	      goto end;
	    }
	}
      
      throw DhDXException(ERROR_BAD_PARAMETER, "Input '" + name +
			  "' must be null or a list of integers.");
    }

 end:  
  return;
}

// print the input to a string
template<>
std::string DhDXInput< std::vector< int > >::print() {
  
  std::string s = "'" + name + "'=";
  if (null) s += "(null)";
  else s += "{" + DhPrintVector(value) + "}";
  return s;

}


//------------------------------------------------------------------
// Section of member functions for the 'string' type
//------------------------------------------------------------------

// constructor for the string type
template<>
DhDXInput< std::string >::DhDXInput(const char *_name,
				    int _index, Object *in) {

  name = _name;
  index = _index;

  null = (in[index] == NULL);

  if (!null)
    {
      char *p_char;
      
      if (DXExtractString(in[index], &p_char) == NULL)
	throw DhDXException(ERROR_BAD_PARAMETER, "Input '" + name +
			    "' must be null or a string.");

      value = p_char;
    }
}


// print the input to a string
template<>
std::string DhDXInput< std::string >::print() {
  
  std::string s = "'" + name + "'=";
  
  if (null)
    s += "(null)";
  else
    s += value;
  
  return s;
}

// Class instantiations
template class DhDXInput< int >;
template class DhDXInput< float >;
template class DhDXInput< std::vector< int > >;
template class DhDXInput< std::string >;

