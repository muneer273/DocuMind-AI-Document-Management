import os,tempfile,unittest,io,subprocess,sys
from pathlib import Path
from docx import Document
from pypdf import PdfWriter
from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject
from fastapi.testclient import TestClient
TEMP=tempfile.TemporaryDirectory()
os.environ['DOCUMIND_DB']=str(Path(TEMP.name)/'test.db')
os.environ['DOCUMIND_MODE']='local'
os.environ.pop('DOCUMIND_OLLAMA_MODEL',None)
from server.app import app

class API(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=TestClient(app)
        cls.manager=cls.login('manager');cls.analyst=cls.login('analyst')
    @classmethod
    def login(cls,role):
        r=cls.c.post('/api/auth/login',json={'email':role+'@documind.test','password':'DocuDemo123!'})
        assert r.status_code==200,r.text
        return {'Authorization':'Bearer '+r.json()['token']}
    def upload(self,name,data,h=None,visibility='private'):
        return self.c.post('/api/documents',headers=h or self.manager,files={'file':(name,data)},data={'visibility':visibility})
    def test_auth(self):
        self.assertEqual(self.c.get('/api/documents').status_code,401)
        self.assertEqual(self.c.post('/api/auth/login',json={'email':'manager@documind.test','password':'wrong'}).status_code,401)
    def test_seed_and_citations(self):
        r=self.c.post('/api/ask',headers=self.analyst,json={'query':'How early should employees submit annual leave requests?'}).json()
        self.assertIn('14 calendar days',r['answer'])
        self.assertTrue(r['sources'])
        for sentence in r['answer'].split('\n\n'):
            text,_,idx=sentence.rpartition(' [')
            source=next(s for s in r['sources'] if s['citation']==int(idx.rstrip(']')))
            self.assertIn(text,source['text'])
    def test_private_upload_scope(self):
        r=self.upload('private.txt',b'Zylophonic xenotoken is exclusively visible to the document owner and manager.')
        self.assertEqual(r.status_code,201,r.text);id=r.json()['id']
        self.assertEqual(self.c.get(f'/api/documents/{id}',headers=self.analyst).status_code,404)
        self.assertEqual(self.c.post('/api/ask',headers=self.analyst,json={'query':'Zylophonic xenotoken'}).json()['sources'],[])
        self.assertEqual(self.c.post('/api/search',headers=self.analyst,json={'query':'Zylophonic xenotoken','document_id':id}).status_code,404)
        self.assertTrue(self.c.post('/api/ask',headers=self.manager,json={'query':'Zylophonic xenotoken'}).json()['sources'])
        self.assertEqual(self.c.delete(f'/api/documents/{id}',headers=self.manager).status_code,200)
        self.assertEqual(self.c.post('/api/search',headers=self.manager,json={'query':'Zylophonic xenotoken'}).json()['results'],[])
    def test_docx_edit_and_duplicate(self):
        d=Document();d.add_paragraph('Fictional onboarding code is Indigo Falcon.');b=io.BytesIO();d.save(b)
        r=self.upload('onboarding.docx',b.getvalue(),self.analyst,'shared')
        self.assertEqual(r.status_code,201,r.text);id=r.json()['id']
        self.assertEqual(self.upload('copy.docx',b.getvalue(),self.analyst).status_code,409)
        r=self.c.get(f'/api/documents/{id}',headers=self.manager).json()
        self.assertEqual(r['chunks'][0]['locator'],'Paragraph 1')
        self.assertIn('Indigo Falcon',r['summary'][0]['text'])
        self.assertEqual(self.c.put(f'/api/documents/{id}',headers=self.analyst,json={'title':'Updated','category':'HR','language':'EN','visibility':'private'}).status_code,200)
        self.assertEqual(self.c.delete(f'/api/documents/{id}',headers=self.analyst).status_code,200)
    def test_pdf(self):
        w=PdfWriter();p=w.add_blank_page(width=612,height=792)
        font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
        p[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):w._add_object(font)})})
        stream=DecodedStreamObject();stream.set_data(b'BT /F1 12 Tf 50 700 Td (Fictional PDF warranty period is ninety days.) Tj ET')
        p[NameObject('/Contents')]=w._add_object(stream)
        b=io.BytesIO();w.write(b)
        r=self.upload('warranty.pdf',b.getvalue());self.assertEqual(r.status_code,201,r.text)
        id=r.json()['id'];d=self.c.get(f'/api/documents/{id}',headers=self.manager).json()
        self.assertEqual(d['chunks'][0]['locator'],'Page 1');self.assertIn('ninety days',d['chunks'][0]['text'])
        self.c.delete(f'/api/documents/{id}',headers=self.manager)
    def test_validation(self):
        self.assertEqual(self.upload('bad.exe',b'whatever').status_code,400)
        self.assertEqual(self.upload('bad.pdf',b'not a pdf').status_code,400)
        self.assertEqual(self.upload('empty.txt',b' ').status_code,400)
    def test_nonowner(self):
        d=self.c.get('/api/documents',headers=self.analyst).json()['documents'][0]
        self.assertEqual(self.c.delete('/api/documents/'+str(d['id']),headers=self.analyst).status_code,403)
    def test_no_match_and_model_fallback(self):
        r=self.c.post('/api/ask',headers=self.manager,json={'query':'xyzzyquasar nonmatching'}).json()
        self.assertEqual(r['sources'],[])
        r=self.c.post('/api/ask',headers=self.manager,json={'query':'annual leave requests','use_model':True}).json()
        self.assertEqual(r['method'],'extractive');self.assertIn('not configured',r['notice'])
    def test_retrieval_examples(self):
        for query,title,expected in [
            ('annual leave requests','Employee Handbook','14 calendar days'),
            ('expense claims deadline','Expense & Travel Guide','30 calendar days'),
            ('statusrapport hver fredag','Prosjektstyring – rutiner','hver fredag'),
            ('tofaktorautentisering tilgang','Informasjonssikkerhet – håndbok','tofaktorautentisering'),
            ('P1 critical initial response','Customer Support SLA','30 minutes'),
            ('passwords characters','IT Security Policy','14 characters')]:
            with self.subTest(query=query):
                r=self.c.post('/api/search',headers=self.manager,json={'query':query}).json()['results']
                self.assertEqual(r[0]['title'],title);self.assertIn(expected,r[0]['text'])
    def test_public_demo(self):
        code="""
from fastapi.testclient import TestClient
from server.app import app
c=TestClient(app)
assert c.get('/api/health').json()['mode']=='readonly'
assert len(c.get('/api/documents').json()['documents'])==6
assert c.post('/api/auth/login',json={'email':'manager@documind.test','password':'DocuDemo123!'}).status_code==403
assert c.post('/api/documents',files={'file':('a.txt',b'hello')}).status_code==403
assert c.delete('/api/documents/1').status_code==403
assert c.post('/api/ask',json={'query':'annual leave requests'}).json()['sources']
"""
        p=subprocess.run([sys.executable,'-c',code],env={**os.environ,'DOCUMIND_MODE':'readonly','DOCUMIND_DB':str(Path(TEMP.name)/'public.db')},capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr)
    def test_static_build(self):
        if not Path('client/dist/index.html').exists():self.skipTest('Build client first')
        self.assertEqual(self.c.get('/').status_code,200)
        self.assertIn('DocuMind',self.c.get('/').text)
        for p in Path('client/dist/assets').glob('*'):
            self.assertEqual(self.c.get('/assets/'+p.name).status_code,200)
if __name__=='__main__':unittest.main()
