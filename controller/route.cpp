// Routes a two-layer board on a 0.1 mm grid with level, upright and 45 degree tracks only.
// route input.txt seed seconds backcost viacost > tracks.txt
// Every net takes its cheapest way. Where two nets want the same spot, that spot gets dearer each round, until every net has a way of its own (the PathFinder method).
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <queue>
#include <algorithm>
#include <chrono>
#include <random>
#include <string>
#include <iostream>
#include <fstream>
using namespace std; typedef float F;
int W,H,N,C; vector<int> hard[5]; vector<unsigned char> occ[5]; vector<F> hist[5];
struct Net{ string name; int big; vector<vector<int>> g; vector<int> cells[5]; vector<vector<int>> paths; bool bad=false,open=false; };
vector<Net> net; vector<pair<int,int>> disk(F r){ vector<pair<int,int>> d; int q=ceil(r); for(int x=-q;x<=q;x++) for(int y=-q;y<=q;y++) if(x*x+y*y<r*r-1e-4||(r==5&&x*x+y*y==25&&x*y)) d.push_back({x,y}); return d; }
int main(int c,char**v){
 ifstream in(v[1]); int seed=atoi(v[2]); double secs=atof(v[3]); F back=atof(v[4]),viac=atof(v[5]); mt19937 rng(seed); auto t0=chrono::steady_clock::now(); auto T=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};
 in>>W>>H>>N; C=(W+1)*H+H; for(int m=0;m<5;m++){ hard[m].assign(C,-2); occ[m].assign(C,0); hist[m].assign(C,0); int n; in>>n; while(n--){ int a,b; in>>a>>b; if(a<C) hard[m][a]=b; } }
 net.resize(N); for(auto&n:net){ int k; in>>n.name>>n.big>>k; n.g.resize(k); for(auto&g:n.g){ int q; in>>q; g.resize(q); for(int&x:g) in>>x; } }
 // how near another net's track or via centre may come. [mine: thin, wide, via][theirs: thin, wide, via], in cells
 F half[3]={1,2,3}; vector<pair<int,int>> D[3][3]; for(int a=0;a<3;a++) for(int b=0;b<3;b++) D[a][b]=disk(half[a]+half[b]+2);
 vector<int> stamp[5]; for(auto&s:stamp) s.assign(C,-1); int tick=0;
 auto add=[&](Net&n){ tick++; for(auto&s:n.cells) s.clear(); auto mark=[&](int m,int q,vector<pair<int,int>>&d){ int x=q/H,y=q%H; for(auto&p:d){ int a=x+p.first,b=y+p.second; if(a<0||b<0||a>=W||b>=H) continue; int i=a*H+b; if(stamp[m][i]!=tick){ stamp[m][i]=tick; n.cells[m].push_back(i); occ[m][i]++; } } };
  for(auto&p:n.paths) for(size_t i=0;i<p.size();i++){ int q=p[i]/2,k=p[i]%2; bool via=i+1<p.size()&&p[i+1]/2==q; if(via) for(int l=0;l<2;l++){ mark(l,q,D[2][0]); mark(2+l,q,D[2][1]); } if(via) mark(4,q,D[2][2]); mark(k,q,D[n.big][0]); mark(2+k,q,D[n.big][1]); mark(4,q,D[n.big][2]); } };
 auto rip=[&](Net&n){ for(int m=0;m<5;m++){ for(int i:n.cells[m]) occ[m][i]--; n.cells[m].clear(); } n.paths.clear(); };
 vector<F> best(2*C); vector<int> seen(2*C,0),from(2*C),tgt(2*C,0); vector<char> dir(2*C),done(2*C); int run=0,tg=0; F pres=.6; int DX[8]={1,1,0,-1,-1,-1,0,1},DY[8]={0,1,1,1,0,-1,-1,-1};
 auto route=[&](int id){ Net&n=net[id]; n.open=false; vector<char> in_(n.g.size(),0); vector<int> tree=n.g[0]; in_[0]=1; int left=n.g.size()-1;
  while(left){ tg++; int X0=1e9,X1=-1,Y0=1e9,Y1=-1; for(size_t j=0;j<n.g.size();j++) if(!in_[j]) for(int s:n.g[j]){ tgt[s]=tg; int x=s/2/H,y=s/2%H; X0=min(X0,x);X1=max(X1,x);Y0=min(Y0,y);Y1=max(Y1,y); }
   auto h=[&](int q){ int x=q/H,y=q%H; int a=max({X0-x,0,x-X1}),b=max({Y0-y,0,y-Y1}); return (max(a,b)+.414f*min(a,b)); };
   run++; typedef pair<F,int> P; priority_queue<P,vector<P>,greater<P>> Q; for(int s:tree){ int m=n.big*2+s%2; int o=hard[m][s/2]; if(o!=-2&&o!=id) continue; seen[s]=run; best[s]=0; from[s]=-1; dir[s]=-1; done[s]=0; Q.push({h(s/2),s}); }
   int end=-1; while(!Q.empty()){ int s=Q.top().second; Q.pop(); if(done[s]) continue; done[s]=1; if(tgt[s]==tg){ end=s; break; } int q=s/2,k=s%2,x=q/H,y=q%H; F g=best[s]; int d=dir[s];
    auto relax=[&](int t,F ng,int e){ if(seen[t]==run&&(done[t]||best[t]<=ng)) return; seen[t]=run; best[t]=ng; from[t]=s; dir[t]=e; done[t]=0; Q.push({ng+h(t/2),t}); };
    for(int e=0;e<8;e++){ if(d>=0){ int u=abs(e-d); u=min(u,8-u); if(u>1) continue; } int a=x+DX[e],b=y+DY[e]; if(a<3||b<3||a>W-3||b>H-3) continue; int r=a*H+b,m=n.big*2+k,o=hard[m][r]; if(o!=-2&&o!=id) continue;
     F u=(e&1)?1.414f:1; F w=u*((k?back:1)+hist[m][r])*(1+pres*occ[m][r])+((d>=0&&e!=d)?.8f:0); relax(r*2+k,g+w,e); }
    int o=hard[4][q]; if(o==-2||o==id){ int m=n.big*2+1-k,p=hard[m][q]; if(p==-2||p==id) relax(q*2+1-k,g+(viac+4*hist[4][q])*(1+pres*occ[4][q]),-1); } }
   if(end<0){ n.open=true; return; }
   vector<int> p; for(int s=end;s>=0;s=from[s]) p.push_back(s); reverse(p.begin(),p.end()); n.paths.push_back(p); tree.insert(tree.end(),p.begin(),p.end());
   for(size_t j=0;j<n.g.size();j++) if(!in_[j]&&find(n.g[j].begin(),n.g[j].end(),end)!=n.g[j].end()){ in_[j]=1; left--; tree.insert(tree.end(),n.g[j].begin(),n.g[j].end()); } } };
 vector<int> ord; for(int i=0;i<N;i++) if(net[i].g.size()) ord.push_back(i);
 auto clash=[&](Net&n){ int k=0; for(auto&p:n.paths) for(size_t i=0;i<p.size();i++){ int m=n.big*2+p[i]%2; if(occ[m][p[i]/2]>1) k++; if(i+1<p.size()&&p[i+1]/2==p[i]/2&&occ[4][p[i]/2]>1) k++; } return k; };
 int it=0,conf=0,cl=0; vector<Net> keep; int kb=1e9; for(;T()<secs;it++){ shuffle(ord.begin(),ord.end(),rng); for(int i:ord){ if(it&&!clash(net[i])&&!net[i].open) continue; rip(net[i]); route(i); add(net[i]); if(T()>secs) break; }
  conf=cl=0; for(int i:ord){ int k=clash(net[i]); if(k){ conf++; cl+=k; Net&n=net[i]; for(auto&p:n.paths) for(size_t j=0;j<p.size();j++){ int q=p[j]/2,m=n.big*2+p[j]%2; if(occ[m][q]>1) for(int a=m%2;a<4;a+=2) hist[a][q]+=.35; if(j+1<p.size()&&p[j+1]/2==q&&occ[4][q]>1) hist[4][q]+=.35; } } }
  int open=0; for(int i:ord) open+=net[i].open; if(conf+open*3<kb) kb=conf+open*3,keep=net; if(!conf) break; pres=min(pres*1.12f,30.f); }
 bool ok=!conf; if(!ok) net=keep;
 int vias=0,open=0; double L=0; for(int i:ord){ Net&n=net[i]; if(n.open){ open++; fprintf(stderr,"OPEN %s\n",n.name.c_str()); } for(auto&p:n.paths){ printf("%s %d %zu",n.name.c_str(),n.big,p.size()); for(size_t j=0;j<p.size();j++){ printf(" %d",p[j]); if(j){ if(p[j]/2==p[j-1]/2) vias++; else { int a=p[j]/2,b=p[j-1]/2; L+=hypot(a/H-b/H,a%H-b%H)/10; } } } puts(""); } }
 fprintf(stderr,"seed %d back %g via %g: %d rounds, %.0f s, clashing nets %d, open %d, %.0f mm, %d vias\n",seed,back,viac,it,T(),ok?0:kb,open,L,vias); }
