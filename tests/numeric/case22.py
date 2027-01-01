"""[VRML] Use atan2 and accurate quarter turns."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
source = (root / "src/exec/dxmods/vrml.c").read_text()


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


code = part('static int write_transform(Matrix mat,int *trans_two)\n{','\n}\n')
probe('''typedef struct {float A[3][3],b[3];} Matrix;
typedef struct {float x,y,z;} Vector;
FILE *fp;
#define DGetRotationOfMatrix(m,v,s) (*(s)=0,*(v)=(Vector){0})
''' + code + '''
}
int main(void){int t=0;char buf[1024]={0};fp=tmpfile();assert(fp);
Matrix m={{{0,1,0},{-1,0,0},{0,0,1}},{1,2,3}};int ok=write_transform(m,&t);
rewind(fp);fread(buf,1,sizeof(buf)-1,fp);fclose(fp);
double x;assert(ok && strstr(buf,"translation 1") && sscanf(strstr(buf,"rotation"),"rotation 0 0 1 %lf",&x)==1 && fabs(x-acos(-1)/2)<1e-7);
}''')
