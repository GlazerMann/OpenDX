"""[GLYPH] Widen Jacobi rotation arithmetic for large tensors."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/exec/dxmods/eigen.c").read_text()


def part(start, end):
    first = source.index(start)
    return source[first:source.index(end, first + len(start))]


def probe(code, cpp=False):
    with tempfile.TemporaryDirectory() as directory:
        exe = Path(directory) / "probe"
        compiler = os.environ.get("CXX", "c++") if cpp else os.environ.get("CC", "cc")
        headers = "#include <math.h>\n#include <float.h>\n#include <assert.h>\n#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n"
        subprocess.run([compiler, "-std=c++17" if cpp else "-std=c99", "-x",
                        "c++" if cpp else "c", "-", "-lm", "-o", str(exe)],
                       input=headers + code, text=True, check=True)
        subprocess.run([str(exe)], check=True)


probe('''#define Error int
#define ERROR 0
#define OK 1
#define DXSetError(...) ((void)0)
#define _dxfEigenVector(a,n) calloc(n+1,sizeof(float))
#define _dxfEigenFreeVector(x,i) free(x)
''' + part('#define CYCLE(', '#undef CYCLE') + '''
int main(void){
float a[4][4]={{0},{0,-2e38f,1e38f},{0,1e38f,2e38f},{0}},v[4][4],d[4];
float *A[]={0,a[1],a[2],a[3]},*V[]={0,v[1],v[2],v[3]};
assert(_dxfEigen(A,3,d,V));
for(int i=1;i<=2;i++){
 double x=v[1][i],y=v[2][i],l=d[i]/1e38;
 assert(fabs(fabs(l)-sqrt(5))<1e-5);
 assert(fabs(x*x+y*y-1)<1e-5 && fabs(-2*x+y-l*x)<1e-5 && fabs(x+2*y-l*y)<1e-5);
}
}''')
