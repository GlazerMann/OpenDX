/*
 * (C) COPYRIGHT International Business Machines Corp. 1994
 * 
 * Permission to use, copy, modify, and distribute this software and its
 * documentation for any purpose and without fee is hereby granted, 
 * provided that the above copyright notice appear in all copies and that
 * both that copyright notice and this permission notice appear in 
 * supporting documentation, and that the name of IBM not be
 * used in advertising or publicity pertaining to distribution of the
 * software without specific prior written permission. 
 * 
 * THE SOFTWARE IS PROVIDED "AS-IS" AND WITHOUT WARRANTY OF ANY KIND,       
 * EXPRESS, IMPLIED OR OTHERWISE, INCLUDING WITHOUT LIMITATION, ANY        
 * WARRANTY OF MERCHANTABILITY OR FITNESS FOR A PARTICULAR PURPOSE.       
 *
 * IBM DISCLAIMS ALL WARRANTIES WITH REGARD TO THIS SOFTWARE, INCLUDING
 * ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR
 * PURPOSE. IN NO EVENT SHALL IBM BE LIABLE FOR ANY SPECIAL, INDIRECT
 * OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS
 * OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE 
 * OR OTHER TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE
 * OR PERFORMANCE OF THIS SOFTWARE.
 */


#include <ctype.h>
#include <errno.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int isfound(int *buffer, int *indices, int nindices, int *values, int nvalues)
{
    int i, j;
    for (i = 0; i < nindices; ++i) {
	for (j = 0; j < nvalues; ++j) {
	    if (buffer[indices[i]] == values[j])
		return 1;
	}
    }
    return 0;
}

static int read_grid_size(const char *text, int dimensions[3])
{
    for (int axis = 0; axis < 3; ++axis) {
        char *end;
        errno = 0;
        long value = strtol(text, &end, 10);
        if (errno == ERANGE || end == text || value < 1 || value > INT_MAX ||
            (*end && !isspace((unsigned char)*end)))
            return 0;
        dimensions[axis] = (int)value;
        text = end;
    }
    return 1;
}

/* The loops and DX item counts below use int indices. */
static int grid_count(int x, int y, int z)
{
    if (x <= 0 || y <= 0 || z <= 0 || x > INT_MAX / y || x * y > INT_MAX / z) {
        fprintf(stderr, "Invalid Fluent grid dimensions\n");
        exit(EXIT_FAILURE);
    }
    return x * y * z;
}

static void *grid_array(int count, size_t element_size)
{
    if ((size_t)count > SIZE_MAX / element_size) {
        fprintf(stderr, "Fluent grid allocation is too large\n");
        exit(EXIT_FAILURE);
    }
    void *array = malloc((size_t)count * element_size);
    if (!array) {
        fprintf(stderr, "Cannot allocate Fluent grid data\n");
        exit(EXIT_FAILURE);
    }
    return array;
}

int main(int argc, char *argv[])
{
    char  *basefile;
    char  *unvfile;
    char  *allfiles;
    char  text[500];
    char  *found, **speciesnames = NULL;
    char  s[2], speciesname[500];
    int	  index, numi, numj, numk, i, j, k;
    int   neighbor[8];
    int	  celli, cellj, cellk;
    int	  celltype, celltypenumber;
    int	  numdim=0, xyz, uvw, vdim;
    int   line;
    int	  nspecies=0;
    int	  speciescount=0;
    int   eflag=0, tflag=0, pflag=0, sflag=0, evflag=0, vflag=0, dflag=0;
    int  tcflag=0, shflag=0, tkflag=0, teflag=0;
    float datavalue;
    float *positionbuffer, *velocitybuffer = NULL;
    int cell_items = 0, grid_items = 0, grid_values = 0;
    int velocity_components = 0;
    int   *cellbuffer;
    int    invalids[1];
    int    ninvalids = 0;
    int    inlets[64];
    int    ninlets = 0;
    int    nactct = 0;

    FILE  *input;

    if(argc != 2){
	    printf("Usage: %s fluent_universal_file_name \n",argv[0]);
	    exit(1);
    }

    allfiles       = (char *)malloc(strlen(argv[argc-1])+50);
    basefile       = (char *)malloc(strlen(argv[argc-1])+50);
    unvfile        = (char *)malloc(strlen(argv[argc-1])+50);
    strcpy(unvfile,argv[argc - 1]);

    input = fopen(unvfile,"r");
    if (input == NULL){
	    perror(unvfile);
	    exit(1);
    }
     
    while (fgets(text, 500, input) != NULL){
	found = strstr(text, "GRID SIZE");
	if (found){
                int dimensions[3];
		if (!fgets(text, 500, input) || !read_grid_size(text, dimensions) ||
		    dimensions[0] < 2 || dimensions[1] < 2 || velocitybuffer) {
		    fprintf(stderr, "Invalid GRID SIZE in %s\n", unvfile);
		    exit(1);
		}
		celli = dimensions[0];
		cellj = dimensions[1];
		cellk = dimensions[2];
		numi = celli - 1;
		numj = cellj - 1;
		if(cellk==1) numk=1; else numk = cellk-1;
		cell_items = grid_count(celli, cellj, cellk);
		grid_items = grid_count(numi, numj, numk);
		numdim = numk > 1 ? 3 : 2;
		grid_values = grid_count(grid_items, numdim, 1);
		if(numk>1){ 
		    printf("Object \"connectionsarray\" class gridconnections" 
			" counts %d %d %d\n", numi, numj, numk);
		    printf("attribute \"element type\" string \"cubes\"\n");
		}
		else{ 
		    printf("Object \"connectionsarray\" class gridconnections"
			" counts %d %d \n", numi, numj);
		    printf("attribute \"element type\" string \"quads\"\n");
		}
		printf("attribute \"ref\" string \"positions\"\n");
	}
	found = strstr(text, "CELL TYPE TABLE");
	if (found){
	    if (!fgets(text, 500, input) || sscanf(text, "%d", &nactct) != 1) {
		fprintf(stderr, "Invalid CELL TYPE TABLE count in %s\n", unvfile);
		exit(1);
	    }
	    for (i=0; i<nactct; i++){
		if (!fgets(text, 500, input) ||
		    sscanf(text, "%d %1s", &celltypenumber, s) != 2) {
		    fprintf(stderr, "Invalid CELL TYPE TABLE entry in %s\n", unvfile);
		    exit(1);
		}
		if(s[0] == 'I'){
		    inlets[ninlets++]= celltypenumber;
		}
		if(s[0] == '.'){
		    invalids[ninvalids]= celltypenumber;
		    ninvalids=1;
		}
	    }
	}
	if (!numdim)
	    continue;

	found = strstr(text, "CURVILINEAR");
	if (found){
	    printf("Object \"positionsarray\" class array type float rank 1" 
		" shape %d items %d data follows\n", numdim, grid_items);
	    positionbuffer=grid_array(grid_values, sizeof(float));
	    for (xyz=0; xyz<numdim; xyz++){
		for (k=0; k<numk; k++){
		    for (j=0; j<numj; j++){
			for (i=0; i<numi; i++){
			    fscanf(input, "%f", &datavalue);
			    index=(k*(numj*numi)+j*numi+i)*numdim+xyz;
			    positionbuffer[index]=datavalue;
			}
		    }
		}
	    }
	    for (i=0; i<numi; i++){
		for (j=0; j<numj; j++){
		    for (k=0; k<numk; k++){
			for (xyz=0; xyz<numdim; xyz++){
			    index=(k*(numj*numi)+j*numi+i)*numdim+xyz;
			    printf("%f ",positionbuffer[index]);
			}
			printf("\n");
		    }
		}
	    }
	    free(positionbuffer);
	}
	found = strstr(text, "CELL TYPES");
	if (found){
	    cellbuffer=grid_array(cell_items, sizeof(int));
	    for (k=0; k<cellk; k++){
		for (j=0; j<cellj; j++){
		    for (i=0; i<celli; i++){
			fscanf(input, "%d", &celltype);
			index=(k*(cellj*celli)+j*celli+i);
			cellbuffer[index]=celltype;
		    }
		}
	    }
	    printf("Object \"invalidpositionsarray\" class array type byte rank 0 items %d data follows\n", grid_items);
	    if (numdim==3){
		for (i=0; i<numi; i++){
		    for (j=0; j<numj; j++){
			for (k=0; k<numk; k++){
			    neighbor[0]=((i+0)+(j+0)*celli+(k+0)*(cellj*celli));
			    neighbor[1]=((i+1)+(j+0)*celli+(k+0)*(cellj*celli));
			    neighbor[2]=((i+0)+(j+1)*celli+(k+0)*(cellj*celli));
			    neighbor[3]=((i+1)+(j+1)*celli+(k+0)*(cellj*celli));
			    neighbor[4]=((i+0)+(j+0)*celli+(k+1)*(cellj*celli));
			    neighbor[5]=((i+1)+(j+0)*celli+(k+1)*(cellj*celli));
			    neighbor[6]=((i+0)+(j+1)*celli+(k+1)*(cellj*celli));
			    neighbor[7]=((i+1)+(j+1)*celli+(k+1)*(cellj*celli));
			    if (isfound(cellbuffer, neighbor, 8,
					invalids, ninvalids))
				printf("00 ");
			    else
				printf("01 ");
			}
			printf("\n");
		    }
		}
	    }
	    else{
		for (i=0; i<numi; i++){
		    for (j=0; j<numj; j++){
			neighbor[0]=((i+0)+(j+0)*celli);
			neighbor[1]=((i+1)+(j+0)*celli);
			neighbor[2]=((i+0)+(j+1)*celli);
			neighbor[3]=((i+1)+(j+1)*celli);
			if (isfound(cellbuffer, neighbor, 4, 
				    invalids, ninvalids))
			    printf("00 ");
			else
			    printf("01 ");
		    }
		    printf("\n");
		}
	    }
	    printf("attribute \"dep\" string \"positions\"\n");
	    printf("Object \"inletsarray\" class array type byte rank 0 items %d data follows\n", grid_items);
	    if (numdim==3){
		for (i=0; i<numi; i++){
		    for (j=0; j<numj; j++){
			for (k=0; k<numk; k++){
			    neighbor[0]=((i+0)+(j+0)*celli+(k+0)*(cellj*celli));
			    neighbor[1]=((i+1)+(j+0)*celli+(k+0)*(cellj*celli));
			    neighbor[2]=((i+0)+(j+1)*celli+(k+0)*(cellj*celli));
			    neighbor[3]=((i+1)+(j+1)*celli+(k+0)*(cellj*celli));
			    neighbor[4]=((i+0)+(j+0)*celli+(k+1)*(cellj*celli));
			    neighbor[5]=((i+1)+(j+0)*celli+(k+1)*(cellj*celli));
			    neighbor[6]=((i+0)+(j+1)*celli+(k+1)*(cellj*celli));
			    neighbor[7]=((i+1)+(j+1)*celli+(k+1)*(cellj*celli));
			    {
				if (isfound(cellbuffer, neighbor, 8, 
					inlets, ninlets))
				    printf("01 ");
				else
				    printf("00 ");
			    }
			}
			printf("\n");
		    }
		}
	    }
	    else{
		for (i=0; i<numi; i++){
		    for (j=0; j<numj; j++){
			neighbor[0]=((i+0)+(j+0)*celli);
			neighbor[1]=((i+1)+(j+0)*celli);
			neighbor[2]=((i+0)+(j+1)*celli);
			neighbor[3]=((i+1)+(j+1)*celli);
			{
			    if (isfound(cellbuffer, neighbor, 4, 
				    inlets, ninlets))
			    printf("01 ");
			else
			    printf("00 ");
			}
		    }
		    printf("\n");
		}
	    }
	    printf("attribute \"dep\" string \"positions\"\n");
	    printf("Object \"inletsfield\" class field\n");
	    printf("  component \"connections\" \"connectionsarray\"\n");
	    printf("  component \"positions\" \"positionsarray\"\n");
	    printf("  component \"data\" \"inletsarray\"\n");
	    printf("  component \"invalid positions\" \"invalidpositionsarray\"\n");
	    free(cellbuffer);
	}  
	found = strstr(text, "STATIC PRESSURE");
	if (found){
	    pflag=1;
	    printf("Object \"pressurearray\" class array type float rank 0 items %d data follows\n", grid_items);
	    positionbuffer=grid_array(grid_items, sizeof(float));
	    for (k=0; k<numk; k++){
		for (j=0; j<numj; j++){
		    for (i=0; i<numi; i++){
			fscanf(input, "%f", &datavalue);
			index=(k*(numj*numi)+j*numi+i);
			positionbuffer[index]=datavalue;
		    }
		}
	    }
	    for (i=0; i<numi; i++){
		for (j=0; j<numj; j++){
		    for (k=0; k<numk; k++){
			index=(k*(numj*numi)+j*numi+i);
			printf("%f ", positionbuffer[index]);
			printf("\n");
		    }
		}
	    }
	    printf("Object \"pressurefield\" class field\n");
	    printf("  component \"connections\" \"connectionsarray\"\n");
	    printf("  component \"positions\" \"positionsarray\"\n");
	    printf("  component \"data\" \"pressurearray\"\n");
	    printf("  component \"invalid positions\" \"invalidpositionsarray\"\n");
	    free(positionbuffer);
	}
	found = strstr(text, "U-VELOCITY");
	if (found){
	    if (velocity_components != 0) {
		fprintf(stderr, "Unexpected Fluent U-velocity section\n");
		free(velocitybuffer);
		return EXIT_FAILURE;
	    }
	    velocitybuffer = grid_array(grid_values, sizeof(float));
	    velocity_components = 1;
	    for (k=0; k<numk; k++){
		for (j=0; j<numj; j++){
		    for (i=0; i<numi; i++){
			fscanf(input, "%f", &datavalue);
			index=(k*(numj*numi)+j*numi+i)*numdim+0;
			velocitybuffer[index]=datavalue;
		    }
		}
	    }
	}
	found = strstr(text, "V-VELOCITY");
	if (found){
	    if (velocity_components != 1) {
		fprintf(stderr, "Unexpected Fluent V-velocity section\n");
		free(velocitybuffer);
		return EXIT_FAILURE;
	    }
	    velocity_components = 2;
	    for (k=0; k<numk; k++){
		for (j=0; j<numj; j++){
		    for (i=0; i<numi; i++){
			fscanf(input, "%f", &datavalue);
			index=(k*(numj*numi)+j*numi+i)*numdim+1;
			velocitybuffer[index]=datavalue;
		    }
		}
	    }
	    if(numdim==2){
		printf("Object \"velocityarray\" class array type float rank 1 shape %d items %d data follows\n", numdim, grid_items);
		for (i=0; i<numi; i++){
		    for (j=0; j<numj; j++){
			for (k=0; k<numk; k++){
			    for (xyz=0; xyz<numdim; xyz++){
				index=(k*(numj*numi)+j*numi+i)*numdim+xyz;
				printf("%f ",velocitybuffer[index]);
			    }
			    printf("\n");
			}
		    }
		}
		printf("Object \"velocityfield\" class field\n");
		printf("  component \"connections\" \"connectionsarray\"\n");
		printf("  component \"positions\" \"positionsarray\"\n");
		printf("  component \"data\" \"velocityarray\"\n");
		printf("  component \"invalid positions\" \"invalidpositionsarray\"\n");
		free(velocitybuffer);
		velocitybuffer = NULL;
		velocity_components = 0;
	    }
	}
	found = strstr(text, "W-VELOCITY");
	if (found){
	    if (numdim != 3 || velocity_components != 2) {
		fprintf(stderr, "Unexpected Fluent W-velocity section\n");
		free(velocitybuffer);
		return EXIT_FAILURE;
	    }
	    for (k=0; k<numk; k++){
		for (j=0; j<numj; j++){
		    for (i=0; i<numi; i++){
			fscanf(input, "%f", &datavalue);
			index=(k*(numj*numi)+j*numi+i)*numdim+2;
			velocitybuffer[index]=datavalue;
		    }
		}
	    }
	    if(numdim==3){
		printf("Object \"velocityarray\" class array type float rank 1 shape %d items %d data follows\n", numdim, grid_items);
		for (i=0; i<numi; i++){
		    for (j=0; j<numj; j++){
			for (k=0; k<numk; k++){
			    for (xyz=0; xyz<numdim; xyz++){
				index=(k*(numj*numi)+j*numi+i)*numdim+xyz;
				printf("%f ",velocitybuffer[index]);
			    }
			    printf("\n");
			}
		    }
		}
		printf("Object \"velocityfield\" class field\n");
		printf("  component \"connections\" \"connectionsarray\"\n");
		printf("  component \"positions\" \"positionsarray\"\n");
		printf("  component \"data\" \"velocityarray\"\n");
		printf("  component \"invalid positions\" \"invalidpositionsarray\"\n");
	    }
	    free(velocitybuffer);
	    velocitybuffer = NULL;
	    velocity_components = 0;
	}
	found = strstr(text, "ENTHALPY AND TEMPERATURE");
	if (found){
	    eflag=1;
	    printf("Object \"enthalpyarray\" class array type float rank 0 items %d data follows\n", grid_items);
	    positionbuffer=grid_array(grid_items, sizeof(float));
	    for (k=0; k<numk; k++){
		for (j=0; j<numj; j++){
		    for (i=0; i<numi; i++){
			fscanf(input, "%f", &datavalue);
			index=(k*(numj*numi)+j*numi+i);
			positionbuffer[index]=datavalue;
		    }
		}
	    }
	    for (i=0; i<numi; i++){
		for (j=0; j<numj; j++){
		    for (k=0; k<numk; k++){
			index=(k*(numj*numi)+j*numi+i);
			printf("%f ", positionbuffer[index]);
			printf("\n");
		    }
		}
	    }
	    printf("Object \"enthalpyfield\" class field\n");
	    printf("  component \"connections\" \"connectionsarray\"\n");
	    printf("  component \"positions\" \"positionsarray\"\n");
	    printf("  component \"data\" \"enthalpyarray\"\n");
	    printf("  component \"invalid positions\" \"invalidpositionsarray\"\n");
	    free(positionbuffer);
	    tflag=1;
	    printf("Object \"temperaturearray\" class array type float rank 0 items %d data follows\n", grid_items);
	    positionbuffer=grid_array(grid_items, sizeof(float));
	    for (k=0; k<numk; k++){
		for (j=0; j<numj; j++){
		    for (i=0; i<numi; i++){
			fscanf(input, "%f", &datavalue);
			index=(k*(numj*numi)+j*numi+i);
			positionbuffer[index]=datavalue;
		    }
		}
	    }
	    for (i=0; i<numi; i++){
		for (j=0; j<numj; j++){
		    for (k=0; k<numk; k++){
			index=(k*(numj*numi)+j*numi+i);
			printf("%f ", positionbuffer[index]);
			printf("\n");
		    }
		}
	    }
	    printf("Object \"temperaturefield\" class field\n");
	    printf("  component \"connections\" \"connectionsarray\"\n");
	    printf("  component \"positions\" \"positionsarray\"\n");
	    printf("  component \"data\" \"temperaturearray\"\n");
	    printf("  component \"invalid positions\" \"invalidpositionsarray\"\n");
	    free(positionbuffer);
	}
	found = strstr(text, "271 PROPERTIES: DEN, EFF VIS, VIS, THERM COND, SPEC HEAT");
	if (found){
	    dflag=1;
	    printf("Object \"densityarray\" class array type float rank 0 items %d data follows\n", grid_items);
	    positionbuffer=grid_array(grid_items, sizeof(float));
	    for (k=0; k<numk; k++){
		for (j=0; j<numj; j++){
		    for (i=0; i<numi; i++){
			fscanf(input, "%f", &datavalue);
			index=(k*(numj*numi)+j*numi+i);
			positionbuffer[index]=datavalue;
		    }
		}
	    }
	    for (i=0; i<numi; i++){
		for (j=0; j<numj; j++){
		    for (k=0; k<numk; k++){
			index=(k*(numj*numi)+j*numi+i);
			printf("%f ", positionbuffer[index]);
			printf("\n");
		    }
		}
	    }
	    printf("Object \"densityfield\" class field\n");
	    printf("  component \"connections\" \"connectionsarray\"\n");
	    printf("  component \"positions\" \"positionsarray\"\n");
	    printf("  component \"data\" \"densityarray\"\n");
	    printf("  component \"invalid positions\" \"invalidpositionsarray\"\n");
	    evflag=1;
	    printf("Object \"eviscosityarray\" class array type float rank 0 items %d data follows\n", grid_items);
	    positionbuffer=grid_array(grid_items, sizeof(float));
	    for (k=0; k<numk; k++){
		for (j=0; j<numj; j++){
		    for (i=0; i<numi; i++){
			fscanf(input, "%f", &datavalue);
			index=(k*(numj*numi)+j*numi+i);
			positionbuffer[index]=datavalue;
		    }
		}
	    }
	    for (i=0; i<numi; i++){
		for (j=0; j<numj; j++){
		    for (k=0; k<numk; k++){
			index=(k*(numj*numi)+j*numi+i);
			printf("%f ", positionbuffer[index]);
			printf("\n");
		    }
		}
	    }
	    printf("Object \"eviscosityfield\" class field\n");
	    printf("  component \"connections\" \"connectionsarray\"\n");
	    printf("  component \"positions\" \"positionsarray\"\n");
	    printf("  component \"data\" \"eviscosityarray\"\n");
	    printf("  component \"invalid positions\" \"invalidpositionsarray\"\n");
	    free(positionbuffer);
	    vflag=1;
	    printf("Object \"viscosityarray\" class array type float rank 0 items %d data follows\n", grid_items);
	    positionbuffer=grid_array(grid_items, sizeof(float));
	    for (k=0; k<numk; k++){
		for (j=0; j<numj; j++){
		    for (i=0; i<numi; i++){
			fscanf(input, "%f", &datavalue);
			index=(k*(numj*numi)+j*numi+i);
			positionbuffer[index]=datavalue;
		    }
		}
	    }
	    for (i=0; i<numi; i++){
		for (j=0; j<numj; j++){
		    for (k=0; k<numk; k++){
			index=(k*(numj*numi)+j*numi+i);
			printf("%f ", positionbuffer[index]);
			printf("\n");
		    }
		}
	    }
	    printf("Object \"viscosityfield\" class field\n");
	    printf("  component \"connections\" \"connectionsarray\"\n");
	    printf("  component \"positions\" \"positionsarray\"\n");
	    printf("  component \"data\" \"viscosityarray\"\n");
	    printf("  component \"invalid positions\" \"invalidpositionsarray\"\n");
	    free(positionbuffer);
	    tcflag=1;
	    printf("Object \"conductivityarray\" class array type float rank 0 items %d data follows\n", grid_items);
	    positionbuffer=grid_array(grid_items, sizeof(float));
	    for (k=0; k<numk; k++){
		for (j=0; j<numj; j++){
		    for (i=0; i<numi; i++){
			fscanf(input, "%f", &datavalue);
			index=(k*(numj*numi)+j*numi+i);
			positionbuffer[index]=datavalue;
		    }
		}
	    }
	    for (i=0; i<numi; i++){
		for (j=0; j<numj; j++){
		    for (k=0; k<numk; k++){
			index=(k*(numj*numi)+j*numi+i);
			printf("%f ", positionbuffer[index]);
			printf("\n");
		    }
		}
	    }
	    printf("Object \"conductivityfield\" class field\n");
	    printf("  component \"connections\" \"connectionsarray\"\n");
	    printf("  component \"positions\" \"positionsarray\"\n");
	    printf("  component \"data\" \"conductivityarray\"\n");
	    printf("  component \"invalid positions\" \"invalidpositionsarray\"\n");
	    free(positionbuffer);
	    shflag=1;
	    printf("Object \"specheatarray\" class array type float rank 0 items %d data follows\n", grid_items);
	    positionbuffer=grid_array(grid_items, sizeof(float));
	    for (k=0; k<numk; k++){
		for (j=0; j<numj; j++){
		    for (i=0; i<numi; i++){
			fscanf(input, "%f", &datavalue);
			index=(k*(numj*numi)+j*numi+i);
			positionbuffer[index]=datavalue;
		    }
		}
	    }
	    for (i=0; i<numi; i++){
		for (j=0; j<numj; j++){
		    for (k=0; k<numk; k++){
			index=(k*(numj*numi)+j*numi+i);
			printf("%f ", positionbuffer[index]);
			printf("\n");
		    }
		}
	    }
	    printf("Object \"specheatfield\" class field\n");
	    printf("  component \"connections\" \"connectionsarray\"\n");
	    printf("  component \"positions\" \"positionsarray\"\n");
	    printf("  component \"data\" \"specheatarray\"\n");
	    printf("  component \"invalid positions\" \"invalidpositionsarray\"\n");
	    free(positionbuffer);
	}

	found = strstr(text, "SPECIES");
	if (found){
	    if (!fgets(text, 500, input) || sscanf(text, "%d", &nspecies) != 1) {
		fprintf(stderr, "Invalid SPECIES count in %s\n", unvfile);
		exit(1);
	    }
	    speciesnames=(char**)malloc(nspecies*sizeof(char*));
	    for (speciescount=0; speciescount<nspecies; speciescount++){
		fgets(text, 500, input);
		strcpy(speciesname, text);
		speciesnames[speciescount] = strdup(speciesname);
		printf("Object \"%sarray\" class array type float rank 0 "
			"items %d data follows\n",
			speciesname, grid_items);
		positionbuffer=grid_array(grid_items, sizeof(float));
		for (k=0; k<numk; k++){
		    for (j=0; j<numj; j++){
			for (i=0; i<numi; i++){
			    fscanf(input, "%f", &datavalue);
			    index=(k*(numj*numi)+j*numi+i);
			    positionbuffer[index]=datavalue;
			}
		    }
		}
		/* Get the last newline */
		fgets(text, 500, input);

		for (i=0; i<numi; i++){
		    for (j=0; j<numj; j++){
			for (k=0; k<numk; k++){
			    index=(k*(numj*numi)+j*numi+i);
			    printf("%f ", positionbuffer[index]);
			    printf("\n");
			}
		    }
		}
		printf("Object \"%sfield\" class field\n", speciesname);
		printf("  component \"connections\" \"connectionsarray\"\n");
		printf("  component \"positions\" \"positionsarray\"\n");
		printf("  component \"data\" \"%sarray\"\n",speciesname);
		printf("  component \"invalid positions\" \"invalidpositionsarray\"\n");
		free(positionbuffer);
	    }
	}

	found = strstr(text, "TURB. KINETIC ENERGY");
	if (found){
	    tkflag=1;
	    printf("Object \"turbkinarray\" class array type float rank 0 items %d data follows\n", grid_items);
	    positionbuffer=grid_array(grid_items, sizeof(float));
	    for (k=0; k<numk; k++){
		for (j=0; j<numj; j++){
		    for (i=0; i<numi; i++){
			fscanf(input, "%f", &datavalue);
			index=(k*(numj*numi)+j*numi+i);
			positionbuffer[index]=datavalue;
		    }
		}
	    }
	    for (i=0; i<numi; i++){
		for (j=0; j<numj; j++){
		    for (k=0; k<numk; k++){
			index=(k*(numj*numi)+j*numi+i);
			printf("%f ", positionbuffer[index]);
			printf("\n");
		    }
		}
	    }
	    printf("Object \"turbkinfield\" class field\n");
	    printf("  component \"connections\" \"connectionsarray\"\n");
	    printf("  component \"positions\" \"positionsarray\"\n");
	    printf("  component \"data\" \"turbkinarray\"\n");
	    printf("  component \"invalid positions\" \"invalidpositionsarray\"\n");
	    free(positionbuffer);
	}
	found = strstr(text, "TURB. ENERGY DISSIPATION");
	if (found){
	    teflag=1;
	    printf("Object \"turbenergyarray\" class array type float rank 0 items %d data follows\n", grid_items);
	    positionbuffer=grid_array(grid_items, sizeof(float));
	    for (k=0; k<numk; k++){
		for (j=0; j<numj; j++){
		    for (i=0; i<numi; i++){
			fscanf(input, "%f", &datavalue);
			index=(k*(numj*numi)+j*numi+i);
			positionbuffer[index]=datavalue;
		    }
		}
	    }
	    for (i=0; i<numi; i++){
		for (j=0; j<numj; j++){
		    for (k=0; k<numk; k++){
			index=(k*(numj*numi)+j*numi+i);
			printf("%f ", positionbuffer[index]);
			printf("\n");
		    }
		}
	    }
	    printf("Object \"turbenergyfield\" class field\n");
	    printf("  component \"connections\" \"connectionsarray\"\n");
	    printf("  component \"positions\" \"positionsarray\"\n");
	    printf("  component \"data\" \"turbenergyarray\"\n");
	    printf("  component \"invalid positions\" \"invalidpositionsarray\"\n");
	    free(positionbuffer);
	}
    } 


    if (!numdim || velocity_components != 0) {
        fprintf(stderr, "Missing Fluent grid size or incomplete velocity data\n");
        free(velocitybuffer);
        fclose(input);
        return EXIT_FAILURE;
    }
    printf("Object \"fluentdata\" class group\n");
    printf("  member \"inlets\" value \"inletsfield\"\n");
    printf("  member \"pressure\" value \"pressurefield\"\n");
    printf("  member \"velocity\" value \"velocityfield\"\n");
    if (eflag) {printf("  member \"enthalpy\" value \"enthalpyfield\"\n");}
    if (tflag) {printf("  member \"temperature\" value \"temperaturefield\"\n");}
    if (dflag) {printf("  member \"density\" value \"densityfield\"\n");}
    if (evflag) {printf("  member \"eviscosity\" value \"eviscosityfield\"\n");}
    if (vflag) {printf("  member \"viscosity\" value \"viscosityfield\"\n");}
    if (tcflag) {printf("  member \"thermcond\" value \"conductivityfield\"\n");}
    if (shflag) {printf("  member \"specheat\" value \"specheatfield\"\n");}
    if (speciesnames) {
	for (speciescount=0; speciescount<nspecies; speciescount++){
	    printf("  member \"%s\" value \"%sfield\"\n", 
		speciesnames[speciescount], speciesnames[speciescount]);
	    free(speciesnames[speciescount]);
	}
	free(speciesnames);
    }
    if (tkflag) {printf("  member \"turbkin\" value \"turbkinfield\"\n");}
    if (teflag) {printf("  member \"turbenergy\" value \"turbenergyfield\"\n");}
    fclose(input);
}
