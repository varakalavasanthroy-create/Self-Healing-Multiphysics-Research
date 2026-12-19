import hashlib, json, math, sqlite3, uuid
from pathlib import Path
from pydantic import BaseModel, ConfigDict, Field, model_validator

ROOT=Path(__file__).resolve().parents[1]

class CapsuleGeometry(BaseModel):
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False)
    matrix_mm: tuple[float,float,float]
    diameter_mm: float=Field(gt=0)
    shell_mm: float=Field(gt=0)
    @model_validator(mode='after')
    def topology(self):
        if min(self.matrix_mm)<=self.diameter_mm or 2*self.shell_mm>=self.diameter_mm:
            raise ValueError('Capsule must fit strictly inside matrix with a nonzero core')
        return self
    def volumes(self):
        r=self.diameter_mm/2; core=4*math.pi*(r-self.shell_mm)**3/3
        outer=4*math.pi*r**3/3
        return {'matrix_mm3':math.prod(self.matrix_mm)-outer,'shell_mm3':outer-core,'core_mm3':core}

class ElasticCase(BaseModel):
    """Uniaxial bar verification case, not a composite material model."""
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False)
    label: str=Field(pattern=r'^[A-Za-z0-9_-]{1,64}$')
    length_mm: float=Field(gt=0,le=1000)
    area_mm2: float=Field(gt=0,le=10000)
    modulus_mpa: float=Field(gt=0,le=1e7)
    force_n: float=Field(gt=0,le=1e6)
    elements: int=Field(ge=2,le=100,strict=True)
    synthetic: bool=True
    source: str=Field(min_length=5)
    def expected(self):
        return self.force_n*self.length_mm/(self.area_mm2*self.modulus_mpa)

def register(case,db=None):
    db=Path(db or ROOT/'cases/registry.sqlite'); db.parent.mkdir(parents=True,exist_ok=True)
    payload=case.model_dump_json(); digest=hashlib.sha256(payload.encode()).hexdigest()
    with sqlite3.connect(db) as con:
        con.execute('CREATE TABLE IF NOT EXISTS cases (id TEXT PRIMARY KEY, sha256 TEXT UNIQUE, parameters TEXT NOT NULL)')
        con.execute('INSERT OR IGNORE INTO cases VALUES (?,?,?)',(uuid.uuid4().hex,digest,payload))
        return con.execute('SELECT id FROM cases WHERE sha256=?',(digest,)).fetchone()[0]

def output_dir(case_id):
    p=ROOT/'results'/case_id/uuid.uuid4().hex; p.mkdir(parents=True,exist_ok=False); return p

def save_json(path,data):
    path=Path(path); tmp=path.with_suffix('.tmp'); tmp.write_text(json.dumps(data,indent=2,allow_nan=False)); tmp.replace(path)

def validate_displacement(value,case,tolerance=0.01):
    if not math.isfinite(value) or abs(value-case.expected())>tolerance*abs(case.expected()):
        raise ValueError('Displacement failed analytical verification')

def resources(path,min_ram_gib=8,min_disk_gib=20):
    import psutil, shutil
    if psutil.virtual_memory().available<min_ram_gib*1024**3: raise RuntimeError('Insufficient available RAM')
    if shutil.disk_usage(path).free<min_disk_gib*1024**3: raise RuntimeError('Insufficient scratch space')
