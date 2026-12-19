import unittest,numpy as np
from common import HERE
from domain_j import shape,quadrature,evaluate,domain,integrate,face_graph,SIGNS
class DomainJTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=np.load(HERE/'independent_runs/I_L0_A02/fields.npz')
        cls.x=cls.data['x'];cls.u=cls.data['u'];cls.c=cls.data['conn'];cls.front=cls.data['front']
        cls.mat=cls.data['material'];cls.types=cls.data['etype'];cls.E=float(cls.data['E']);cls.nu=float(cls.data['nu'])
        cls.graph=face_graph(cls.c)
    def fields(self,u=None,x=None,conn=None,mat=None):
        return evaluate(self.x if x is None else x,self.u if u is None else u,self.c if conn is None else conn,self.mat if mat is None else mat,self.types,self.E,self.nu,2)
    def dom(self,x=None,front=None,normal=(0,1,0),extension=(1,0,0)):
        return domain(self.x if x is None else x,self.c,self.front if front is None else front,2,.000125,.0005,normal,extension,graph=self.graph)
    def test_shape_partition_and_derivatives(self):
        N,D=shape([[.13,-.27,.31],[0,0,0]])
        np.testing.assert_allclose(N.sum(axis=1),1,atol=1e-14);np.testing.assert_allclose(D.sum(axis=1),0,atol=1e-14)
    def test_affine_element_and_quadrature(self):
        A=np.array([[.01,.02,0],[0,.03,.04],[0,0,-.01]])
        f=evaluate(SIGNS*2,SIGNS*2@A.T,np.arange(8)[None,:],np.array([1]),np.array([185]),self.E,self.nu,3)
        np.testing.assert_allclose(f['G'],np.broadcast_to(A,f['G'].shape),atol=1e-13)
        self.assertAlmostEqual(f['volume'][0],64,places=11)
        x,w=quadrature(3);self.assertAlmostEqual(float(sum(w*x[:,0]**4)),8/5,places=13)
    def test_zero_field(self):
        J,*_=integrate(self.fields(u=np.zeros_like(self.u)),self.c,self.dom());self.assertEqual(J,0)
    def test_rigid_translation(self):
        a=integrate(self.fields(),self.c,self.dom())[0]
        b=integrate(self.fields(u=self.u+[.001,-.002,.003]),self.c,self.dom())[0]
        self.assertAlmostEqual(a,b,delta=abs(a)*1e-10)
    def test_infinitesimal_rigid_rotation_zero(self):
        A=np.array([[0,-.02,.03],[.02,0,.04],[-.03,-.04,0]])
        f=self.fields(u=self.x@A.T)
        reference=abs(integrate(self.fields(),self.c,self.dom())[0])
        self.assertLess(abs(integrate(f,self.c,self.dom())[0])/reference,1e-10)
    def test_rigid_rotation_superposition(self):
        # Linearized objectivity is exact only for symmetric strain; domain J
        # rotation cross terms cancel in the continuum but FE residuals remain.
        # Test stress/energy invariance, not an unjustified exact FE J identity.
        A=np.array([[0,-.002,.003],[.002,0,.004],[-.003,-.004,0]])
        a=self.fields();b=self.fields(u=self.u+self.x@A.T)
        np.testing.assert_allclose(a['stress'],b['stress'],rtol=1e-10,atol=1e-5)
        np.testing.assert_allclose(a['W'],b['W'],rtol=1e-10,atol=1e-7)
    def test_coordinate_rotation(self):
        a=.37;R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
        f=self.fields(x=self.x@R.T,u=self.u@R.T)
        d=self.dom(x=self.x@R.T,normal=R@np.array([0,1,0]),extension=R@np.array([1,0,0]))
        self.assertAlmostEqual(integrate(f,self.c,d)[0],integrate(self.fields(),self.c,self.dom())[0],delta=1e-8)
    def test_units_scaling(self):
        # x,u -> lambda*x,lambda*u leaves strain unchanged, J scales lambda.
        a=7.;f=self.fields(x=a*self.x,u=a*self.u)
        d=domain(a*self.x,self.c,self.front,2,a*.000125,a*.0005,graph=self.graph)
        self.assertAlmostEqual(integrate(f,self.c,d)[0]/a,integrate(self.fields(),self.c,self.dom())[0],delta=1e-9)
    def test_q_front_normalization(self):
        d=self.dom();self.assertAlmostEqual(d['normalization_m'],.0005,places=14)
        self.assertEqual(float(d['q'][self.front[2]]),1.)
        self.assertEqual(float(d['q'][self.front[0]]),0.)
    def test_front_reversal(self):
        a=integrate(self.fields(),self.c,self.dom())[0]
        b=integrate(self.fields(),self.c,self.dom(front=self.front[::-1]))[0]
        self.assertAlmostEqual(a,b,places=10)
    def test_extension_reversal(self):
        d=self.dom();a=integrate(self.fields(),self.c,d)[0];d['extension']=-d['extension']
        self.assertAlmostEqual(integrate(self.fields(),self.c,d)[0],-a,places=10)
    def test_wrong_material(self):
        m=self.mat.copy();m[0]=2
        with self.assertRaises(ValueError):self.fields(mat=m)
    def test_invalid_external_boundary(self):
        with self.assertRaises(ValueError):domain(self.x,self.c,self.front,2,.0001,.002,graph=self.graph)
    def test_corrupt_connectivity(self):
        c=self.c.copy();c[0,0]=len(self.x)
        with self.assertRaises(ValueError):self.fields(conn=c)
    def test_missing_field(self):
        u=self.u.copy();u[0,0]=float('nan')
        with self.assertRaises(ValueError):self.fields(u=u)
    def test_degenerate_jacobian(self):
        with self.assertRaises(ValueError):evaluate(np.zeros((8,3)),np.zeros((8,3)),np.arange(8)[None,:],np.array([1]),np.array([185]),self.E,self.nu,2)
    def test_unsupported_element(self):
        with self.assertRaises(ValueError):evaluate(self.x,self.u,self.c,self.mat,np.full(len(self.c),186),self.E,self.nu,2)
    def test_nonfinite_integration_output(self):
        f=self.fields();f['W'][0,0]=np.nan
        with self.assertRaises(ValueError):integrate(f,self.c,self.dom())
if __name__=='__main__':unittest.main(verbosity=2)
