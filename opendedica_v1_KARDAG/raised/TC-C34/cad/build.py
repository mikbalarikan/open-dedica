from pathlib import Path
import sys
sys.dont_write_bytecode=True
parent=Path(__file__).resolve().parents
sys.path.insert(0,str(parent[3]/'engineering'))
from build import main
if __name__=='__main__':main([parent[1].name])
