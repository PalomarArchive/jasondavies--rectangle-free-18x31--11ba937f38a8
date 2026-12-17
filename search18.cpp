// Assemble the 18 x 31 colouring from two one-colour templates.
// C++17. The output can be checked without this search. See search.md.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <vector>

#ifdef NDEBUG
#error Compile with assertions enabled
#endif

namespace {
using namespace std;
using Mask = uint32_t;
using Bits = uint64_t;
using Colour = array<Mask,31>;
constexpr Mask all = (1<<18)-1;
constexpr Bits rhs = Bits(1)<<42;
int first(Mask m) { return __builtin_ctz(m); }

// Each number is the set of rows of one column. E already uses the
// coordinates of the board. T uses eight consecutive pairs on rows
// 0..15, fixed rows 16 and 17, five fixed columns then thirteen pairs.
constexpr Colour E = {
    3,204,816,5140,10280,82240,164480,6528,9792,98328,147492,
    17416,34820,69664,139280,81,162,261,522,18450,33825,73734,
    135177,20992,41216,66688,133184,24705,36930,68097,132354
};
constexpr Colour T = {
    65539,65548,240,3840,61440,69904,74272,83008,100480,289,
    530,16401,32802,5156,10264,131092,131112,18464,33808,1161,
    2118,137217,140290,4226,8257,16650,33285,4680,8580,148096,164160
};

// On the board H fixes rows 0 and 1 and the five columns below.
// A interchanges consecutive row pairs starting with 0 and 1.
constexpr int fixedCol[5]={0,3,4,5,6};
constexpr int movingCol[13]={1,7,9,11,12,15,16,19,20,23,24,27,28};
int row(int i) { return 2+4*(i/2)+(i&1); } // H pair i is row(i), row(i)+2.
int exchange(int j) { return j<3 ? j : (j%2 ? j+1 : j-1); }
int mate(int j) { return j<3 ? j : (j%2 ? j+1 : j-1); }
int member(int j,int sign) { return movingCol[j]+(j<3?1:2)*sign; }

void check(const Colour& c,int size) {
    int sum=0;
    for (int i=0; i<31; ++i) {
        assert(c[i]<=all);
        sum+=__builtin_popcount(c[i]);
        for (int j=0; j<i; ++j) assert(__builtin_popcount(c[i]&c[j])<=1);
    }
    assert(sum==size);
}

// Pack ten block counts as digits in base eight. A acts on this
// vector by exchanging adjacent digits. Sums of four have no carries.
Mask counts(Mask x) {
    Mask w=(x&1)+((x&2)<<2);
    for (int i=0; i<8; ++i)
        w|=Mask(__builtin_popcount((x>>row(i))&5))<<(6+3*i);
    return w;
}
Mask swapCounts(Mask x) {
    Mask y=0;
    for (int i=0; i<10; ++i) y|=((x>>(3*i))&7)<<(3*(i^1));
    return y;
}

struct Place {
    array<int,8> r; // board row pair -> native row pair
    array<int,5> c; // native fixed column -> index in fixedCol
};
struct Option {
    Mask used;
    int x,y,z,w;
};
struct Search {
    map<Mask,vector<Place>> classes;
    Mask complement=15|(30u<<24);
    Mask target[13], value[2][13], both[2][13];
    Place pos[2];
    vector<Option> choices[8];
    Option path[8];
    int column[2][13];
    uint64_t layouts=0, covers=0, solutions=0;
    bool exhaustive=false;

    void index() {
        check(E,110);
        check(T,112);
        int fixed[8]{},heavy[8]{};
        Mask forbidden[8]{};
        for (int i=0; i<8; ++i) {
            int d=0;
            for (int j=0; j<31; ++j) if (T[j]>>(2*i)&1) {
                ++d;
                if (j<5) fixed[i]=j;
            }
            assert(d==6 || d==7);
            heavy[i]=d-6;
            for (int j=0; j<5; ++j)
                if (E[fixedCol[j]]>>row(i)&1) forbidden[i]=1<<j;
        }
        for (int i=0; i<8; i+=2)
            complement|=(31^forbidden[i])<<(4+5*(i/2));
        for (int j=0; j<13; ++j)
            target[j]=counts(all)-counts(E[movingCol[j]]);
        for (int j=0; j<13; ++j) assert(swapCounts(target[j])==target[mate(j)]);

        // Place one copy of T together with its A-image. The low
        // four bits mark row groups containing a seven. The next four
        // sets of five bits mark their occupied fixed columns. The last
        // five bits specify the occupied cells in fixed row zero.
        Place v{{0,1,2,3,4,5,6,7},{0,1,2,3,4}};
        auto& p=v.r;
        auto& z=v.c;
        do {
            Mask hi=0;
            for (int i=0; i<8; ++i) if (heavy[p[i]]) hi|=1<<(i/2);
            if (__builtin_popcount(hi)!=2) continue;
            do {
                if (!z[0] || !z[1]) continue;
                Mask key=hi|(((1u<<z[0])|(1u<<z[1]))<<24);
                for (int i=0; i<8; i+=2) {
                    int g=z[fixed[p[i]]], h=z[fixed[p[i+1]]];
                    if (h) h=h%2 ? h+1 : h-1;
                    Mask occ=(1<<g)|(1<<h);
                    if (g==h || (occ&forbidden[i])) {
                        key=0;
                        break;
                    }
                    key|=occ<<(4+5*(i/2));
                }
                if (key) classes[key].push_back(v);
            } while (next_permutation(z.begin(),z.end()));
        } while (next_permutation(p.begin(),p.end()));
    }

    void setRows(int b,const Place& p) {
        pos[b]=p;
        for (int j=0; j<13; ++j) {
            Mask x=T[2*j+5], m=x>>16;
            for (int i=0; i<8; ++i) if ((x>>(2*p.r[i]))&3) m|=1<<row(i);
            Mask u=value[b][j]=counts(m);
            both[b][j]=u+swapCounts(u);
        }
    }

    bool options() {
        for (int j=0; j<3; ++j) {
            choices[j].clear();
            for (int x=0; x<13; ++x) for (int y=0; y<13; ++y)
                if (both[0][x]+both[1][y]==target[j])
                    choices[j].push_back({(1u<<x)|(1u<<(13+y)),x,y,-1,-1});
            if (choices[j].empty()) return false;
        }

        // Join sums of two columns against the A-images of two more.
        // The hash table stores all 169 sums and checks equality in full.
        int head[1024]{},next[170]{},n=0;
        Mask sums[170];
        auto hash=[](Mask x){return (x*2654435761u)>>22;};
        for (int x=0; x<13; ++x) for (int y=0; y<13; ++y) {
            Mask v=swapCounts(value[0][x]+value[1][y]);
            int h=hash(v);
            sums[++n]=v;
            next[n]=head[h];
            head[h]=n;
        }
        for (int j=3; j<8; ++j) {
            choices[j].clear();
            for (int x=0; x<13; ++x) for (int y=0; y<13; ++y) {
                Mask v=target[2*j-3]-value[0][x]-value[1][y];
                for (int k=head[hash(v)]; k; k=next[k]) if (sums[k]==v) {
                    int z=(k-1)/13,w=(k-1)%13;
                    if (z==x || w==y) continue;
                    Mask used=(1u<<x)|(1u<<(13+y))|(1u<<z)|(1u<<(13+w));
                    choices[j].push_back({used,x,y,z,w});
                }
            }
            if (choices[j].empty()) return false;
        }
        return true;
    }

    void print(const int *sign) const {
        array<string,18> board;
        for (auto& line:board) line=string(31,'-');
        auto put=[&](int i,int j,int colour) {
            assert(board[i][j]=='-');
            board[i][j]=char('0'+colour);
        };
        auto putPair=[&](int i,int j,int b) {
            put(i,j,2*b);
            put(i^1,exchange(j),2*b+1);
        };
        for (int j=0; j<31; ++j)
            for (Mask m=E[j]; m; m&=m-1) put(first(m),j,4);
        for (int b=0; b<2; ++b) {
            int dest[18];
            dest[16]=0;
            dest[17]=1;
            for (int i=0; i<8; ++i) for (int s=0; s<2; ++s)
                dest[2*pos[b].r[i]+s]=row(i)+2*(s^sign[b*21+i]);
            for (int j=0; j<5; ++j)
                for (Mask m=T[j]; m; m&=m-1)
                    putPair(dest[first(m)],fixedCol[pos[b].c[j]],b);
            for (int j=0; j<13; ++j) for (int g=0; g<2; ++g) {
                int t=5+2*column[b][j]+(g^sign[b*21+8+j]);
                for (Mask m=T[t]; m; m&=m-1)
                    putPair(dest[first(m)],member(j,g),b);
            }
        }
        for (int i=0; i<18; ++i) {
            assert(board[i].find('-')==string::npos);
            for (int j=0; j<i; ++j) {
                int seen[5]{};
                for (int k=0; k<31; ++k)
                    if (board[i][k]==board[j][k]) {
                        int x=board[i][k]-'0';
                        assert(!seen[x]);
                        ++seen[x];
                    }
            }
        }
        for (const auto& line:board) cout<<line<<'\n';
    }

    bool orient() {
        ++covers;
        for (int j=0; j<8; ++j) {
            int m=j<3 ? j : j*2-3;
            column[0][m]=path[j].x;
            column[1][m]=path[j].y;
            if (j>=3) {
                column[0][m+1]=path[j].z;
                column[1][m+1]=path[j].w;
            }
        }
        // A pair of occupied matchings on a 2 x 2 block must have
        // opposite orientations. Each row or column flip adds one.
        Bits basis[42]{};
        int rank=0;
        for (int j=0; j<13; ++j) for (int i=0; i<8; ++i) {
            int w=E[movingCol[j]]>>row(i)&5;
            Bits eq=w==4 ? 0 : rhs;
            int hits=!!w;
            for (int b=0; b<2; ++b) for (int g=0; g<2; ++g) {
                int r=i^g, t=g?mate(j):j;
                int z=T[5+2*column[b][t]]>>(2*pos[b].r[r])&3;
                if (!z) continue;
                assert(z!=3);
                ++hits;
                eq^=(Bits(1)<<(21*b+r))|(Bits(1)<<(21*b+8+t));
                if ((z==2)^(g && (j==1 || j==2))) eq^=rhs;
            }
            assert(hits==2);
            while (eq) {
                int v=__builtin_ctzll(eq);
                if (v==42) return false;
                if (!basis[v]) {
                    basis[v]=eq;
                    ++rank;
                    break;
                }
                eq^=basis[v];
            }
        }
        int sign[43]{};
        sign[42]=1;
        for (int r=41; r>=0; --r)
            for (Bits v=basis[r]&~(Bits(1)<<r); v; v&=v-1)
                sign[r]^=sign[__builtin_ctzll(v)];
        ++solutions;
        cerr<<"Solution at layout "<<layouts<<", cover "<<covers
            <<", binary rank "<<rank<<'\n';
        if (solutions==1) print(sign);
        return !exhaustive;
    }

    bool cover(Mask left,Mask used) {
        if (!left) return orient();
        int best=1000000,sel=-1;
        for (int i=0; i<8; ++i) if ((left>>i)&1) {
            int n=0;
            for (auto& t:choices[i]) if (!(t.used&used) && ++n==best) break;
            if (!n) return false;
            if (n<best) best=n,sel=i;
        }
        for (auto& t:choices[sel]) if (!(t.used&used)) {
            path[sel]=t;
            if (cover(left^(1<<sel),used|t.used)) return true;
        }
        return false;
    }

    bool run() {
        index();
        for (auto& [k,v]:classes) {
            auto it=classes.find(complement^k);
            if (it==classes.end() || k>=it->first) continue;
            for (auto& a:v) {
                setRows(0,a);
                for (auto& b:it->second) {
                    ++layouts;
                    setRows(1,b);
                    if (options() && cover(255,0)) return true;
                }
            }
        }
        cerr<<layouts<<" layouts, "<<covers<<" covers, "
            <<solutions<<" consistent system"<<(solutions==1 ? "" : "s")<<'\n';
        return solutions>0;
    }
};
} // namespace

int main(int argc,char** argv) {
    Search search;
    if (argc==2 && string(argv[1])=="--all") search.exhaustive=true;
    else if (argc!=1) return 2;
    return search.run()?0:1;
}
