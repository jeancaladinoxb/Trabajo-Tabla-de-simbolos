class Token:
    def __init__(self, tipo, valor, linea, col):
        self.tipo = tipo
        self.valor = valor
        self.linea = linea
        self.col = col
    def __repr__(self):
        return "Token(%s,%r,%s,%s)" % (self.tipo,self.valor,self.linea,self.col)

class Scanner:
    PAL_CLAVE = {'def','if','for','while','class','return','pass','and','or','not','in','is','True','False','None'}
    DOS = ['==','!=','<=','>=','//','**']
    UNO = set('+-*/%=:,()[]{}<>')
    def __init__(self, texto):
        self.texto = texto
        self.i = 0
        self.linea = 1
        self.col = 1
        self.indents = [0]
        self.toks = []
        self._scan()
    def _peek(self):
        return self.texto[self.i] if self.i < len(self.texto) else ''
    def _nextc(self):
        c = self._peek()
        self.i += 1
        if c == '\n':
            self.linea += 1
            self.col = 1
        else:
            self.col += 1
        return c
    def _add(self, t, v):
        self.toks.append(Token(t,v,self.linea,self.col))
    def _num(self, start):
        s = start
        while self._peek().isdigit():
            s += self._nextc()
        if self._peek() == '.':
            s += self._nextc()
            while self._peek().isdigit():
                s += self._nextc()
        return s
    def _id(self, start):
        s = start
        while self._peek().isalnum() or self._peek() == '_':
            s += self._nextc()
        return s
    def _str(self, quote):
        out = ''
        while True:
            c = self._nextc()
            if c == '':
                break
            if c == '\\':
                n = self._nextc()
                if n == 'n':
                    out += '\n'
                elif n == 't':
                    out += '\t'
                elif n == 'r':
                    out += '\r'
                else:
                    out += n
            elif c == quote:
                break
            else:
                out += c
        return out
    def _scan(self):
        inicio = True
        while self.i < len(self.texto):
            c = self._peek()
            if c in ' \t':
                if inicio:
                    cnt = 0
                    while self._peek() in ' \t':
                        ch = self._nextc()
                        cnt += 1 if ch == ' ' else 4
                    if self._peek() in ('\n',''):
                        continue
                    if cnt > self.indents[-1]:
                        self.indents.append(cnt)
                        self._add('INDENT','INDENT')
                    while cnt < self.indents[-1]:
                        self.indents.pop()
                        self._add('DEDENT','DEDENT')
                    inicio = False
                    continue
                else:
                    self._nextc()
                    continue
            if c == '\n':
                self._nextc()
                self._add('NEWLINE','\\n')
                inicio = True
                continue
            if c == '#':
                while self._peek() not in ('\n',''):
                    self._nextc()
                continue
            if c.isdigit():
                num = self._num(self._nextc())
                self._add('num',num)
                inicio = False
                continue
            if c in ('"',"'"):
                q = self._nextc()
                s = self._str(q)
                self._add('str',s)
                inicio = False
                continue
            if c.isalpha() or c == '_':
                ident = self._id(self._nextc())
                if ident in self.PAL_CLAVE:
                    self._add(ident,ident)
                else:
                    self._add('id',ident)
                inicio = False
                continue
            two = self.texto[self.i:self.i+2]
            if two in self.DOS:
                self._nextc()
                self._nextc()
                self._add(two,two)
                inicio = False
                continue
            if c in self.UNO:
                self._nextc()
                self._add(c,c)
                inicio = False
                continue
            self._nextc()
        while len(self.indents) > 1:
            self.indents.pop()
            self._add('DEDENT','DEDENT')
        self._add('EOF','EOF')
    def __iter__(self):
        return iter(self.toks)

class ParseError(Exception):
    pass

class Nodo: pass

class Program(Nodo):
    def __init__(self, stmts): self.stmts = stmts

class Func(Nodo):
    def __init__(self, nombre, params, cuerpo):
        self.nombre = nombre
        self.params = params
        self.cuerpo = cuerpo

class Clase(Nodo):
    def __init__(self, nombre, cuerpo):
        self.nombre = nombre
        self.cuerpo = cuerpo

class If(Nodo):
    def __init__(self, cond, cuerpo):
        self.cond = cond
        self.cuerpo = cuerpo

class For(Nodo):
    def __init__(self, var, expr, cuerpo):
        self.var = var
        self.expr = expr
        self.cuerpo = cuerpo

class While(Nodo):
    def __init__(self, cond, cuerpo):
        self.cond = cond
        self.cuerpo = cuerpo

class Assign(Nodo):
    def __init__(self, nombre, expr):
        self.nombre = nombre
        self.expr = expr

class Ret(Nodo):
    def __init__(self, expr):
        self.expr = expr

class Pasa(Nodo): pass

class ExprStmt(Nodo):
    def __init__(self, expr):
        self.expr = expr

class BinOp(Nodo):
    def __init__(self, l, op, r):
        self.l = l
        self.op = op
        self.r = r

class UnOp(Nodo):
    def __init__(self, op, v):
        self.op = op
        self.v = v

class Ident(Nodo):
    def __init__(self, nombre):
        self.nombre = nombre

class Const(Nodo):
    def __init__(self, valor):
        self.valor = valor
        self.tipo = None

class Lista(Nodo):
    def __init__(self, items):
        self.items = items

class Dicc(Nodo):
    def __init__(self, items):
        self.items = items

class Call(Nodo):
    def __init__(self, f, args):
        self.f = f
        self.args = args

class Index(Nodo):
    def __init__(self, base, idx):
        self.base = base
        self.idx = idx

class SintParser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.p = 0
        self.cur = self.tokens[self.p]
    def _eat(self, tipo=None):
        t = self.cur
        if tipo and t.tipo != tipo:
            raise ParseError("Se esperaba %s y vino %s" % (tipo,t.tipo))
        self.p += 1
        self.cur = self.tokens[self.p] if self.p < len(self.tokens) else Token('EOF','EOF',t.linea,t.col)
        return t
    def parse(self):
        stmts = self._stmt_list()
        return Program(stmts)
    def _stmt_list(self):
        res = []
        while self.cur.tipo not in ('DEDENT','EOF'):
            if self.cur.tipo == 'NEWLINE':
                self._eat('NEWLINE')
                continue
            res.append(self._stmt())
        return res
    def _stmt(self):
        t = self.cur.tipo
        if t == 'def': return self._def()
        if t == 'if': return self._if()
        if t == 'for': return self._for()
        if t == 'while': return self._while()
        if t == 'class': return self._class()
        if t == 'return': return self._ret()
        if t == 'pass': return self._pasa()
        if t == 'id':
            nxt = self.tokens[self.p+1]
            if nxt.tipo == '=': return self._assign()
            return self._expr_stmt()
        return self._expr_stmt()
    def _def(self):
        self._eat('def')
        nombre = self._eat('id').valor
        self._eat('(')
        params = self._params()
        self._eat(')')
        self._eat(':')
        self._eat('NEWLINE')
        self._eat('INDENT')
        cuerpo = self._stmt_list()
        self._eat('DEDENT')
        return Func(nombre, params, cuerpo)
    def _params(self):
        res=[]
        if self.cur.tipo == ')':
            return res
        while True:
            n = self._eat('id').valor
            d = None
            if self.cur.tipo == '=':
                self._eat('=')
                d = self._expr()
            res.append((n,d))
            if self.cur.tipo == ',':
                self._eat(',')
                continue
            break
        return res
    def _if(self):
        self._eat('if')
        cond = self._expr()
        self._eat(':')
        self._eat('NEWLINE')
        self._eat('INDENT')
        cuerpo = self._stmt_list()
        self._eat('DEDENT')
        return If(cond,cuerpo)
    def _for(self):
        self._eat('for')
        var = self._eat('id').valor
        self._eat('in')
        ex = self._expr()
        self._eat(':')
        self._eat('NEWLINE')
        self._eat('INDENT')
        cuerpo = self._stmt_list()
        self._eat('DEDENT')
        return For(var,ex,cuerpo)
    def _while(self):
        self._eat('while')
        cond = self._expr()
        self._eat(':')
        self._eat('NEWLINE')
        self._eat('INDENT')
        cuerpo = self._stmt_list()
        self._eat('DEDENT')
        return While(cond,cuerpo)
    def _class(self):
        self._eat('class')
        nombre = self._eat('id').valor
        self._eat(':')
        self._eat('NEWLINE')
        self._eat('INDENT')
        cuerpo = self._stmt_list()
        self._eat('DEDENT')
        return Clase(nombre,cuerpo)
    def _assign(self):
        nombre = self._eat('id').valor
        self._eat('=')
        e = self._expr()
        self._eat('NEWLINE')
        return Assign(nombre,e)
    def _ret(self):
        self._eat('return')
        if self.cur.tipo=='NEWLINE':
            self._eat('NEWLINE')
            return Ret(None)
        e=self._expr()
        self._eat('NEWLINE')
        return Ret(e)
    def _pasa(self):
        self._eat('pass')
        self._eat('NEWLINE')
        return Pasa()
    def _expr_stmt(self):
        e=self._expr()
        self._eat('NEWLINE')
        return ExprStmt(e)
    def _expr(self):
        l=self._comp()
        while self.cur.tipo in ('and','or'):
            op=self._eat(self.cur.tipo).tipo
            r=self._comp()
            l=BinOp(l,op,r)
        return l
    def _comp(self):
        l=self._arith()
        while self.cur.tipo in ('==','!=','<','>','<=','>=','is','in','not'):
            op=self._eat(self.cur.tipo).tipo
            r=self._arith()
            l=BinOp(l,op,r)
        return l
    def _arith(self):
        l=self._term()
        while self.cur.tipo in ('+','-'):
            op=self._eat(self.cur.tipo).tipo
            r=self._term()
            l=BinOp(l,op,r)
        return l
    def _term(self):
        l=self._factor()
        while self.cur.tipo in ('*','/','//','**','%'):
            op=self._eat(self.cur.tipo).tipo
            r=self._factor()
            l=BinOp(l,op,r)
        return l
    def _factor(self):
        t=self.cur.tipo
        if t=='(':
            self._eat('(')
            e=self._expr()
            self._eat(')')
            return e
        if t=='id':
            n=self._eat('id').valor
            base=Ident(n)
            if self.cur.tipo=='(':
                self._eat('(')
                args=self._args()
                self._eat(')')
                return Call(base,args)
            if self.cur.tipo=='[':
                self._eat('[')
                idx=self._expr()
                self._eat(']')
                return Index(base,idx)
            return base
        if t=='num':
            v=self._eat('num').valor
            if '.' in v:
                c=Const(float(v)); c.tipo='float'
            else:
                c=Const(int(v)); c.tipo='int'
            return c
        if t=='str':
            v=self._eat('str').valor
            c=Const(v); c.tipo='str'
            return c
        if t=='[':
            self._eat('[')
            items=[]
            if self.cur.tipo!=']':
                while True:
                    items.append(self._expr())
                    if self.cur.tipo==',':
                        self._eat(',')
                        continue
                    break
            self._eat(']')
            return Lista(items)
        if t=='{':
            self._eat('{')
            items=[]
            if self.cur.tipo!='}':
                while True:
                    k=self._expr()
                    self._eat(':')
                    v=self._expr()
                    items.append((k,v))
                    if self.cur.tipo==',':
                        self._eat(',')
                        continue
                    break
            self._eat('}')
            return Dicc(items)
        if t in ('True','False','None'):
            val=self._eat(t).tipo
            if val=='True':
                c=Const(True); c.tipo='bool'
            elif val=='False':
                c=Const(False); c.tipo='bool'
            else:
                c=Const(None); c.tipo='none'
            return c
        raise ParseError("Token inesperado "+t)
    def _args(self):
        a=[]
        if self.cur.tipo==')': return a
        while True:
            a.append(self._expr())
            if self.cur.tipo==',':
                self._eat(',')
                continue
            break
        return a

class Entrada:
    def __init__(self, iden, cat, tipo, nivel, offset):
        self.iden=iden
        self.cat=cat
        self.tipo=tipo
        self.nivel=nivel
        self.offset=offset
    def __repr__(self):
        return "Entrada(id=%s,cat=%s,tipo=%s,nivel=%s,offset=%s)"%(self.iden,self.cat,self.tipo,self.nivel,self.offset)

class Tabla:
    def __init__(self):
        self.niveles=[]
    def abrir(self):
        self.niveles.append({})
    def cerrar(self):
        if self.niveles:
            self.niveles.pop()
    def poner(self,iden,cat,tipo,nivel,off):
        if not self.niveles:
            self.abrir()
        self.niveles[-1][iden]=Entrada(iden,cat,tipo,nivel,off)
    def buscar(self,iden):
        for r in reversed(self.niveles):
            if iden in r:
                return r[iden]
        return None
    def copiar(self):
        out={}
        for i,r in enumerate(self.niveles):
            out[i]={k:repr(v) for k,v in r.items()}
        return out

class IR:
    def __init__(self):
        self.ins=[]
        self.tmp=0
        self.lbl=0
    def nuevo_tmp(self):
        self.tmp+=1
        return "t"+str(self.tmp)
    def nueva_lbl(self):
        self.lbl+=1
        return "L"+str(self.lbl)
    def emitir(self,op,a=None,b=None,c=None):
        self.ins.append((op,a,b,c))
    def mostrar(self):
        out=[]
        for i,(op,a,b,c) in enumerate(self.ins):
            p=[str(i)+":",op]
            if a is not None: p.append(str(a))
            if b is not None: p.append(str(b))
            if c is not None: p.append(str(c))
            out.append(" ".join(p))
        return "\n".join(out)

class Generador:
    def __init__(self):
        self.ir=IR()
        self.tabla=Tabla()
        self.nivel=-1
        self.offset=[]
        self.hist=[]
    def abrir(self):
        self.nivel+=1
        self.tabla.abrir()
        self.offset.append(0)
        self.hist.append(("entrar",self.nivel,self.tabla.copiar()))
    def cerrar(self):
        self.hist.append(("salir",self.nivel,self.tabla.copiar()))
        self.tabla.cerrar()
        self.offset.pop()
        self.nivel-=1
    def insertar(self,iden,cat,tipo=None):
        off=self.offset[-1] if self.offset else 0
        self.tabla.poner(iden,cat,tipo,self.nivel,off)
        if self.offset:
            self.offset[-1]=off+1
    def generar(self,n):
        m=getattr(self,'g_'+n.__class__.__name__,None)
        return m(n)
    def g_Program(self,n):
        self.abrir()
        for s in n.stmts:
            self.generar(s)
        self.cerrar()
        return self.ir
    def g_Func(self,n):
        self.insertar(n.nombre,'funcion')
        lbl=self.ir.nueva_lbl()
        self.ir.emitir('label',lbl)
        self.abrir()
        for p,d in n.params:
            self.insertar(p,'param')
            if d is not None:
                t=self.generar(d)
                self.ir.emitir('assign',p,t)
        for s in n.cuerpo:
            self.generar(s)
        self.ir.emitir('ret')
        self.cerrar()
    def g_Clase(self,n):
        self.insertar(n.nombre,'clase')
        self.abrir()
        for s in n.cuerpo:
            self.generar(s)
        self.cerrar()
    def g_If(self,n):
        c=self.generar(n.cond)
        fin=self.ir.nueva_lbl()
        self.ir.emitir('iffalse',c,fin)
        self.abrir()
        for s in n.cuerpo:
            self.generar(s)
        self.cerrar()
        self.ir.emitir('label',fin)
    def g_For(self,n):
        it=self.generar(n.expr)
        inicio=self.ir.nueva_lbl()
        fin=self.ir.nueva_lbl()
        self.ir.emitir('label',inicio)
        nx=self.ir.nuevo_tmp()
        self.ir.emitir('next',it,nx)
        self.ir.emitir('iffalse',nx,fin)
        self.insertar(n.var,'var')
        self.ir.emitir('assign',n.var,nx)
        self.abrir()
        for s in n.cuerpo:
            self.generar(s)
        self.cerrar()
        self.ir.emitir('goto',inicio)
        self.ir.emitir('label',fin)
    def g_While(self,n):
        inicio=self.ir.nueva_lbl()
        fin=self.ir.nueva_lbl()
        self.ir.emitir('label',inicio)
        c=self.generar(n.cond)
        self.ir.emitir('iffalse',c,fin)
        self.abrir()
        for s in n.cuerpo:
            self.generar(s)
        self.cerrar()
        self.ir.emitir('goto',inicio)
        self.ir.emitir('label',fin)
    def g_Assign(self,n):
        v=self.generar(n.expr)
        if not self.tabla.buscar(n.nombre):
            self.insertar(n.nombre,'var')
        self.ir.emitir('assign',n.nombre,v)
    def g_Ret(self,n):
        if n.expr:
            v=self.generar(n.expr)
            self.ir.emitir('ret',v)
        else:
            self.ir.emitir('ret')
    def g_Pasa(self,n):
        self.ir.emitir('nop')
    def g_ExprStmt(self,n):
        return self.generar(n.expr)
    def g_BinOp(self,n):
        l=self.generar(n.l)
        r=self.generar(n.r)
        t=self.ir.nuevo_tmp()
        self.ir.emitir(n.op,l,r,t)
        return t
    def g_UnOp(self,n):
        v=self.generar(n.v)
        t=self.ir.nuevo_tmp()
        self.ir.emitir(n.op,v,None,t)
        return t
    def g_Ident(self,n):
        if not self.tabla.buscar(n.nombre):
            self.insertar(n.nombre,'var')
        return n.nombre
    def g_Const(self,n):
        t=self.ir.nuevo_tmp()
        self.ir.emitir('const',n.valor,None,t)
        return t
    def g_Lista(self,n):
        ts=[]
        for it in n.items:
            ts.append(self.generar(it))
        t=self.ir.nuevo_tmp()
        self.ir.emitir('list',ts,None,t)
        return t
    def g_Dicc(self,n):
        pares=[]
        for k,v in n.items:
            pares.append((self.generar(k),self.generar(v)))
        t=self.ir.nuevo_tmp()
        self.ir.emitir('dict',pares,None,t)
        return t
    def g_Call(self,n):
        args=[]
        for a in n.args:
            args.append(self.generar(a))
        f=n.f.nombre if isinstance(n.f,Ident) else self.generar(n.f)
        t=self.ir.nuevo_tmp()
        self.ir.emitir('call',f,args,t)
        return t
    def g_Index(self,n):
        b=self.generar(n.base)
        i=self.generar(n.idx)
        t=self.ir.nuevo_tmp()
        self.ir.emitir('index',b,i,t)
        return t

def ejecutar(src):
    sc=Scanner(src)
    toks=list(sc)
    p=SintParser(toks)
    ast=p.parse()
    g=Generador()
    g.generar(ast)

    print("ETDS instantaneas:")
    for ev,niv,snap in g.hist:
        print(ev,"nivel=",niv)
        for k,v in snap.items():
            print(" nivel",k,":")
            for name,ent in v.items():
                print("   ",name,"->",ent)

    print("\nCodigo tres direcciones:")
    print(g.ir.mostrar())

if __name__=="__main__":
    ejemplo="def add(a,b):\n    c=a+b\n    return c\n\nx=add(1,2)\n"
    ejecutar(ejemplo)
