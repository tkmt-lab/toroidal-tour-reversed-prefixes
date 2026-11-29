// C++17. All intervals use zero-based integer coordinates.
#include "board.hpp"
#include <map>
#include <memory>
int gcd(int a,int b) {
    a=std::abs(a);
    b=std::abs(b);
    while (b) {
        int remainder=a%b;
        a=b;
        b=remainder;
    }
    return a;
}
using std::string;

int mod(int x, int n) {
    int y = x % n;
    return y < 0 ? y+n : y;
}

Mask prefix(int n, int s) {
    Mask E(n);
    std::fill_n(E.begin(), s, 1);
    return E;
}

// Literal positive first return on Z/n, followed by rotation of sorted ranks.
Vec lemma(const Mask& E, int h) {
    Vec points, rank(E.size(),-1);
    for (int x=0; x<int(E.size()); ++x) if (E[x]) {
        rank[x] = points.size();
        points.push_back(x);
    }
    Vec product;
    for (int x : points) {
        do {
            x -= h;
            if (x<0) x += E.size();
        } while (!E[x]);
        product.push_back((rank[x]+h)%points.size());
    }
    return product;
}

struct Row { long long tests=0, tours=0, mismatches=0; };
std::map<string,Row> stats;
int current_k, current_r;
void test(const string& tag, int s, int observed, int expected) {
    Row& row = stats[tag];
    ++row.tests;
    row.tours += observed==1;
    if (observed!=expected) {
        if (++row.mismatches<=4)
            std::cerr << tag << " k,r,s=" << current_k << ',' << current_r << ',' << s
                      << " got " << observed << " expected " << expected << '\n';
    }
}

int exchange(const Vec& widths) {
    int n = std::accumulate(widths.begin(),widths.end(),0), dst=n;
    Vec next;
    for (int w : widths) {
        if (w<=0) throw std::logic_error("nonpositive width");
        dst -= w;
        for (int j=0;j<w;++j) next.push_back(dst+j);
    }
    return walk(next).cycles;
}

struct Lower {
    int g,d,u,r,m,A,B,c;
    Lower(int h,int residue) : g(gcd(h,residue)),d(h/g),u(residue/g),r(residue),
        m((h+2*r-1)/(2*r)),A((m-1)*r),B(h-m*r),c(std::abs(A-B)) {}
    int cycles(int t) const { return A>B ? gcd(A,B-2*t) : gcd(B,A+2*t); }
    bool excluded(int e) const {
        int fixed=std::max(A,B)/g;
        int rhs=A>B ? B-2*e : A+2*e;
        for (int p=3;p<=fixed;p+=2) if (fixed%p==0) {
            if (rhs%p==0) return true;
            while (fixed%p==0) fixed/=p;
        }
        return false;
    }
};
const Vec four{1,-1,2,-2};

// Integer rounding. The denominator 3r is odd, so there is no half tie.
int nearest_j(int h,int r) { return (2*(h+r)+3*r)/(6*r); }
int triple(int h,int r,int m,int j,int e) {
    int s=j*r+e, w=h+r-3*s, b=std::abs(w);
    if (j<2 || j==m || !(r<s && s<h && b>=1 && b<=r && b%2==1)) return 0;
    return gcd(b,(w>0 ? r-s : s-r)-2*e);
}
int m_length(const Lower& x) {
    if (x.g!=7 || x.u!=3 || x.d%6!=2) return 0;
    int q=(x.d-2)/6;
    return q>=1 && q%55==0 ? 7*(3*q+2)+1 : 0;
}
int inverse_record(int d) { // g=7,u=3 family only
    int inv=(d+1)/3, highest=-1, index=-1;
    for (int j=0;j<=d/2;++j) {
        int pos=(1LL*inv*j)%d;
        if (pos>highest) {highest=pos;index=j;}
    }
    for (int j=d/2+1;j<d;++j)
        if (1LL*inv*j%d>highest) return index+j==d-1 ? j : -1;
    return -1;
}

// Each prefix gets exactly one physical traversal and one lemma count per base.
// A mismatch is recorded even if a later formula agrees with the wrong count.
void small(int h,int r) {
    int k=h+1,n=h+r;
    Lower x(h,r);
    Board board(n,k);
    Vec cache(h,-1);
    auto check = [&](int s) {
        if (cache.at(s)<0) {
            Mask E=prefix(n,s);
            Count raw=board.trace(E);
            if (raw.cells!=n*k) throw std::logic_error("missing board cells");
            cache[s]=raw.cycles;
            test("board_vs_lemma",s,raw.cycles,walk(lemma(E,h)).cycles);
        }
        return cache[s];
    };
    if (2*r>=h) {
        int s=r+1, t=h-r;
        test(2*r==h ? "U_equal" : "U_strict",s,check(s),1);
        Vec prod=lemma(prefix(n,s),h);
        for (int i=0;i<s;++i) {
            int target=i==0 ? t-2 : (i<t ? i-2 : i-1);
            if (prod[i]!=mod(target,s)) throw std::logic_error("U point map");
        }
        int w=h+r-2*s;
        test("E_upper",s,check(s),gcd(w,2));
    } else if (x.u==1) {
        int s=(h+x.g-1)/2;
        test("E_u1",s,check(s),1);
    } else {
        int M=x.m*r;
        for (int t=1-x.g; t<x.g; ++t) {
            if (!t || (r-x.c)%t) continue;
            int s=M+t, physical=check(s);
            string tag=string("L_")+(x.A>x.B ? "A_" : "B_")+(t>0 ? "plus" : "minus");
            test(tag,s,physical,x.cycles(t));
            int b=x.A>x.B ? x.B+r : x.B;
            int p=s-r,q=r+b-s,z=s-b,v=h-s;
            test("L_five",s,physical,exchange({v,s-v,z,q,p}));
            test("L_three",s,physical,exchange({x.B-t,x.c+(x.A>x.B?t:-t),x.A+t}));
        }
        bool all=true;
        for (int e : four) {
            int s=M+e, physical=check(s);
            test("E_normal_count",s,physical,x.cycles(e));
            if ((physical!=1)!=x.excluded(e)) throw std::logic_error("prime obstruction");
            all &= physical!=1;
        }
        if (all) ++stats["E_four_excluded_bases"].tests;
        int j=nearest_j(h,r);
        for (int e : {1,-1}) {
            int pred=triple(h,r,x.m,j,e);
            if (pred) test("E_T_geometry",j*r+e,check(j*r+e),pred);
            if (all && pred) test("E_T_after_four",j*r+e,check(j*r+e),pred);
        }
        int v=x.d-2*x.u;
        if (3*x.u>x.d && v/2<x.g && gcd(v,x.g)==1) {
            for (int sign : {1,-1}) {
                int s=M+sign*(v/2);
                test("L_V",s,check(s),gcd(x.u,x.g-sign));
            }
        }
        int odd=std::max(x.A,x.B)/x.g, factors=0;
        while (odd%2==0) odd/=2;
        for (int p=3;p<=odd;p+=2) if (odd%p==0) {
            ++factors;
            while (odd%p==0) odd/=p;
        }
        if (factors<=1)
            test("L_PP",M,std::min(check(M+1),check(M-1)),1);
        if (factors<=2 && all) throw std::logic_error("two-prime four guarantee");
        if (x.u==3 && x.g==7 && x.d%6==2) {
            int q=(x.d-2)/6;
            if ((q%55==0)!=all || inverse_record(x.d)!=3*q+2)
                throw std::logic_error("M divisor or record");
            int s=7*(3*q+2)+1;
            // The five-width display remains defined before the four exclusions.
            test("E_M_shape",s,check(s),exchange({21*q-1,16,1,20,21*q-6}));
            if (m_length(x)) test("E_M_after_four",s,check(s),1);
        }
    }

    // Entire two-induction lemma, including all integer L and signed representatives.
    for (int s=r+1;s<h;++s) for (int L=(h+s-1)/s;L*s<=h+2*r;++L) {
        int w=h+r-L*s,b=std::abs(w);
        if (!b || b>r) continue;
        int z=w+s-h, angle=(w>0 ? r-s : s-r);
        Vec next(r);
        for (int i=0;i<r;++i) {
            int local=i<b ? mod(i+angle,b) : i;
            next[i]=mod(local+z,r);
        }
        int raw=check(s);
        test("E_induce_twice",s,raw,walk(next).cycles);
        if (b==1 && gcd(z,r)==1) test("E_singleton",s,raw,1);
        for (int t=mod(z+b,r)-b;t<=b;t+=r)
            if (t!=0 && (r-b)%t==0) test("E_induced_gcd",s,raw,gcd(b,angle+t));
    }
}

struct Choice { string rule; Mask E; };

// In the block orbit j*u mod (d+u), recover an increasing subsequence.
// The final block is partial. The lemma checker sees the actual column set.
Mask published_support(const Lower& x,int n) {
    int N=x.d+x.u, need=x.d/2+1;
    Vec tail, prev(N,-1);
    for (int j=0;j<N;++j) {
        int b=(1LL*j*x.u)%N;
        int i=std::lower_bound(tail.begin(),tail.end(),b)-tail.begin();
        if (i>0) prev[b]=tail[i-1];
        if (i==int(tail.size())) tail.push_back(b);
        else tail[i]=b;
        if (int(tail.size())==need) {
            Mask E(n);
            for (int length=(x.g-1)/2;b>=0;b=prev[b],length=x.g)
                std::fill_n(E.begin()+b*x.g,length,1);
            return E;
        }
    }
    return {};
}

Choice old(int h,int r,const Lower& x) {
    int n=h+r,g=x.g;
    for (int D=2;D<=g;++D)
        if (gcd(h,g+D-1)==D) return {"old_short",prefix(n,g+D-1)};
    int common=gcd(h,r-1);
    for (int D=2;D<=common;++D)
        if (common%D==0 && gcd(h,r+D-1)==D)
            return {"old_tail",prefix(n,h-D+1)};
    if (x.d>=4 && x.u==x.d-1) {
        Mask E(n);
        int stride=g%3==0 ? 1 : 2, blocks=g%3==0 ? x.d-1 : x.d/2-1;
        for (int i=0;i<=blocks;++i) {
            int length=i<blocks ? g : (g%3==0 ? 1 : (g+1)/2);
            std::fill_n(E.begin()+i*stride*g,length,1);
        }
        return {"old_B1",E};
    }
    if (x.u==1) return {"old_natural",prefix(n,(h+g-1)/2)};
    return {"old_LIS",published_support(x,n)};
}

Choice new_rule(int h,int r,const Lower& x) {
    int n=h+r;
    if (2*r>=h) return {"U",prefix(n,r+1)};
    if (x.u==1) return {"old_natural",prefix(n,(h+x.g-1)/2)};
    for (int t : four) if (x.cycles(t)==1)
        return {"L_"+std::to_string(t),prefix(n,x.m*r+t)};
    int s=m_length(x);
    if (s) return {"M",prefix(n,s)};
    int j=nearest_j(h,r);
    for (int e : {1,-1}) if (triple(h,r,x.m,j,e)==1)
        return {"T",prefix(n,j*r+e)};
    int v=x.d-2*x.u;
    if (3*x.u>x.d && v/2<x.g && gcd(v,x.g)==1)
        for (int t : {v/2,-v/2}) if (x.cycles(t)==1)
            return {"L_V",prefix(n,x.m*r+t)};
    for (int t=3;t<x.g;++t) if ((r-x.c)%t==0)
        for (int e : {t,-t}) if (x.cycles(e)==1)
            return {"L_divisor",prefix(n,x.m*r+e)};
    return {"outside",{}};
}

void coverage(int h,int r) {
    Lower x(h,r);
    Choice a=old(h,r,x), b=new_rule(h,r,x);
    auto verify = [&](const Choice& c,const string& tag) {
        if (c.E.empty()) {test(tag+"outside",0,0,1);return;}
        int s=std::accumulate(c.E.begin(),c.E.end(),0);
        Mask classes(x.g);
        for (int i=0;i<int(c.E.size());++i) if (c.E[i]) classes[i%x.g]=1;
        if (std::count(classes.begin(),classes.end(),1)!=x.g)
            throw std::logic_error("support misses a class");
        test(tag+c.rule,s,walk(lemma(c.E,h)).cycles,1);
    };
    verify(a.E.empty()?b:a,"cover_old_first/");
    verify(b.E.empty()?a:b,"cover_new_first/");
}

void diagnostic(int g,int q) {
    int d=6*q+2,h=g*d,r=3*g,n=h+r;
    current_k=h+1;current_r=r;
    Lower x(h,r);
    std::unique_ptr<Board> physical;
    if (g==7 && q==55) physical=std::make_unique<Board>(n,h+1);
    auto measure=[&](string label,int s,int prediction) {
        int measured=walk(lemma(prefix(n,s),h)).cycles;
        test("diagnostic/"+label,s,measured,prediction);
        if (physical) {
            Count raw=physical->trace(prefix(n,s));
            if (raw.cells!=n*(h+1)) throw std::logic_error("diagnostic cell total");
            test("diagnostic/board",s,raw.cycles,measured);
        }
        std::cout<<"# "<<label<<" k="<<h+1<<" n="<<n<<" s="<<s<<" cycles="<<measured<<'\n';
    };
    for (int e:four) {
        if (!x.excluded(e)) throw std::logic_error("four exclusions expected");
        measure("N",x.m*r+e,x.cycles(e));
    }
    if (g==7) {
        int expected_length=7*(3*q+2)+1;
        if (m_length(x)!=expected_length) {
            std::cerr<<"M inputs "<<x.g<<','<<x.d<<','<<x.u<<" actual "
                     <<m_length(x)<<" expected "<<expected_length<<'\n';
            throw std::logic_error("missing M selection");
        }
        if (inverse_record(d)!=3*q+2) throw std::logic_error("M record");
        measure("M",m_length(x),1);
    }
    Choice chosen=new_rule(h,r,x);
    if ((g==7 && chosen.rule!="M") || (g==13 && q==25993 && chosen.rule!="T"))
        throw std::logic_error("wrong diagnostic selection");
    int j=nearest_j(h,r);
    for (int e:{1,-1}) {
        int count=gcd(q,2*g-3*e);
        if (triple(h,r,x.m,j,e)!=count) throw std::logic_error("T specialization");
        measure("T",j*r+e,count);
    }
}

int main(int argc,char** argv) {
    if (argc!=2) return 2;
    string mode=argv[1];
    if (mode=="small" || mode=="cover") {
        if (mode=="small") {
            for (const char* key:{"E_M_after_four","E_T_after_four","E_four_excluded_bases"})
                stats.try_emplace(key);
        } else {
            for (const char* key:{"outside","M","T"}) for (const char* order:{"old","new"})
                stats.try_emplace(string("cover_")+order+"_first/"+key);
        }
        int limit=mode=="small"?401:1999;
        for (int k=3;k<=limit;k+=2) for (int r=1;r<k-1;r+=2) {
            if (gcd(k-1,r)<3) continue;
            current_k=k;current_r=r;
            if (mode=="small") small(k-1,r);
            else coverage(k-1,r);
        }
    } else if (mode=="diagnostic") {
        diagnostic(7,55);
        diagnostic(13,25993);
        diagnostic(13,11*17*23*29);
    } else return 2;
    std::cout<<"check,cases,one_cycle,mismatches\n";
    bool ok=true;
    for (const auto& [tag,row]:stats) {
        std::cout<<tag<<','<<row.tests<<','<<row.tours<<','<<row.mismatches<<'\n';
        ok &= row.mismatches==0;
    }
    return ok ? 0 : 1;
}
