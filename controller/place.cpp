// Places the parts of a board by simulated annealing: shortest weighted ratsnest, fewest crossings, no overlaps, parts in line.
// Build: clang++ -O3 -std=c++17 place.cpp -o place      Run: place input.txt seed seconds [start] > placement.json
// start: how hot the search begins. 60 forgets the places in the input; about 5 refines them
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <random>
#include <string>
#include <vector>
using namespace std; typedef double D; struct P{int net; D x,y;}; struct R{D a,b,c,d;}; struct Part{string n; bool fx; D x,y; int r; vector<R> box; vector<vector<P>> pad;}; struct S{D x1,y1,x2,y2;};
int main(int c,char**v){ ifstream f(v[1]); mt19937_64 g(atoi(v[2])); D secs=atof(v[3]), hot=c>4?atof(v[4]):60; auto U=[&]{return uniform_real_distribution<D>(0,1)(g);};
 int N,M,K; f>>N; vector<string> nn(N); vector<D> w(N); for(int i=0;i<N;i++) f>>nn[i]>>w[i];
 f>>M; vector<Part> p(M); for(auto&q:p){int fx,k; f>>q.n>>fx>>q.x>>q.y>>q.r>>k; q.fx=fx; q.r/=90; int n=fx?1:4; if(fx) q.r=0; for(int a=0;a<n;a++){R b; f>>b.a>>b.b>>b.c>>b.d; q.box.push_back(b); vector<P> z(k); for(auto&t:z) f>>t.net>>t.x>>t.y; q.pad.push_back(z);} }
 struct Pr{int a,i,b,j; D w;}; f>>K; vector<Pr> pr(K); for(auto&q:pr) f>>q.a>>q.i>>q.b>>q.j>>q.w; f>>K; vector<pair<int,int>> tw(K); for(auto&q:tw) f>>q.first>>q.second;
 vector<R> in,out; for(auto*L:{&in,&out}){f>>K; L->resize(K); for(auto&q:*L) f>>q.a>>q.b>>q.c>>q.d;}
 vector<vector<pair<int,int>>> net(N); for(int i=0;i<M;i++) for(int j=0;j<(int)p[i].pad[0].size();j++) if(p[i].pad[0][j].net>=0) net[p[i].pad[0][j].net].push_back({i,j});
 vector<vector<int>> of(M); for(int n=0;n<N;n++) if(w[n]>0) for(auto&q:net[n]) if(find(of[q.first].begin(),of[q.first].end(),n)==of[q.first].end()) of[q.first].push_back(n);
 vector<vector<S>> seg(N); vector<D> len(N);
 auto at=[&](int i,int j){auto&q=p[i].pad[p[i].r][j]; return make_pair(p[i].x+q.x,p[i].y+q.y);};
 auto tree=[&](int n){ auto&L=net[n]; int k=L.size(); seg[n].clear(); len[n]=0; if(k<2) return; static vector<pair<D,D>> q; static vector<D> d; static vector<int> from; q.resize(k); d.assign(k,1e9); from.assign(k,0); for(int i=0;i<k;i++) q[i]=at(L[i].first,L[i].second); int u=0; d[0]=-1;
  for(int s=1;s<k;s++){ int b=-1; for(int i=0;i<k;i++) if(d[i]>=0){ D dx=fabs(q[i].first-q[u].first),dy=fabs(q[i].second-q[u].second),e=max(dx,dy)+.414*min(dx,dy); if(e<d[i]) d[i]=e,from[i]=u; if(b<0||d[i]<d[b]) b=i;} len[n]+=d[b]; if(d[b]>.01) seg[n].push_back({q[b].first,q[b].second,q[from[b]].first,q[from[b]].second}); d[b]=-1; u=b; } };
 auto cr=[](const S&a,const S&b){ auto o=[](D x1,D y1,D x2,D y2,D x,D y){return (x2-x1)*(y-y1)-(y2-y1)*(x-x1);}; return o(a.x1,a.y1,a.x2,a.y2,b.x1,b.y1)*o(a.x1,a.y1,a.x2,a.y2,b.x2,b.y2)<0&&o(b.x1,b.y1,b.x2,b.y2,a.x1,a.y1)*o(b.x1,b.y1,b.x2,b.y2,a.x2,a.y2)<0;};
 auto area=[](const R&a,const R&b){D x=min(a.c,b.c)-max(a.a,b.a),y=min(a.d,b.d)-max(a.b,b.b); return x>1e-6&&y>1e-6?x*y+.3*min(x,y)+.05:0;};
 auto box=[&](int i){R b=p[i].box[p[i].r]; return R{b.a+p[i].x,b.b+p[i].y,b.c+p[i].x,b.d+p[i].y};};
 // crossings and overlaps are kept as running totals: only what a move touches is counted again
 D XT=0,OT=0; vector<char> in_set(N);
 auto crossOf=[&](const vector<int>&ch){ D X=0; for(int n:ch) in_set[n]=1; for(int n:ch) if(w[n]>.2) for(int m=0;m<N;m++) if(w[m]>.2&&m!=n&&!(in_set[m]&&m<n)) for(auto&s:seg[n]) for(auto&q:seg[m]) if(cr(s,q)) X++; for(int n:ch) in_set[n]=0; return X; };
 auto place1=[&](int i){ D O=0; if(p[i].fx) return O; R b=box(i); D t=(b.c-b.a)*(b.d-b.b),s=0; for(auto&q:in){D x=min(b.c,q.c)-max(b.a,q.a),y=min(b.d,q.d)-max(b.b,q.b); if(x>0&&y>0) s+=x*y;} if(t-s>1e-4) O+=t-s+.2; for(auto&q:out) O+=area(b,q); return O; };
 auto overOf=[&](int a,int b2){ D O=place1(a)+(b2>=0?place1(b2):0); R A=box(a),B=b2>=0?box(b2):A; for(int j=0;j<M;j++){ if(j==a||j==b2) continue; R q=box(j); O+=area(A,q); if(b2>=0) O+=area(B,q);} if(b2>=0) O+=area(A,B); return O; };
 auto total=[&]{ vector<int> all; for(int n=0;n<N;n++) all.push_back(n); XT=crossOf(all); OT=0; for(int i=0;i<M;i++){ OT+=place1(i); for(int j=i+1;j<M;j++) if(!(p[i].fx&&p[j].fx)) OT+=area(box(i),box(j)); } };
 auto cost=[&](D pen,D*o=0){ D L=0,X=XT,O=OT,A=0; for(int n=0;n<N;n++) L+=w[n]*len[n]; for(auto&q:pr){auto a=at(q.a,q.i),b=at(q.b,q.j); D d=hypot(a.first-b.first,a.second-b.second); L+=q.w*d;}
  static vector<R> b; b.resize(M); for(int i=0;i<M;i++) b[i]=box(i); for(int i=0;i<M;i++){
   D best=1; for(int j=0;j<M;j++) if(j!=i){ if(!p[i].fx&&!p[j].fx){ D dx=fabs(p[i].x-p[j].x),dy=fabs(p[i].y-p[j].y); if(max(dx,dy)<5.2&&min(dx,dy)<.01) best=0; if(j>i&&max(dx,dy)<6.5&&min(dx,dy)>.01&&min(dx,dy)<1.3) A+=.45; } }
   if(!p[i].fx){ for(auto&q:in){ if(fabs(b[i].a-q.a)<.3&&p[i].y>q.b&&p[i].y<q.d||fabs(b[i].c-q.c)<.3&&p[i].y>q.b&&p[i].y<q.d||fabs(b[i].b-q.b)<.3&&(p[i].x<in[0].a||p[i].x>in[0].c||&q==&in[0])) best=min(best,.3); } A+=best; } }   // in line with a neighbour, or along the board's edge
  static D fill[14][11]; for(auto&r:fill) for(D&q:r) q=0; for(int i=0;i<M;i++){ int x0=max(0.,b[i].a/6.5),x1=min(13.,b[i].c/6.5),y0=max(0.,b[i].b/6.5),y1=min(10.,b[i].d/6.5); for(int x=x0;x<=x1;x++) for(int y=y0;y<=y1;y++) fill[x][y]+=max(0.,min(b[i].c,(x+1)*6.5)-max(b[i].a,x*6.5))*max(0.,min(b[i].d,(y+1)*6.5)-max(b[i].b,y*6.5))/42.25; }
  D C=0; for(auto&r:fill) for(D q:r) if(q>.55) C+=(q-.55)*(q-.55); A+=25*C;   // crowding
  for(auto&q:tw){auto&a=p[q.first],&d=p[q.second]; A+=.35*min({fabs(a.x-d.x),fabs(a.y-d.y),4.})+((a.r-d.r)%2?1:0);}
  if(o) o[0]=L,o[1]=X,o[2]=O,o[3]=A; return L+3.2*X+2*A+pen*O; };
 vector<int> mv; for(int i=0;i<M;i++) if(!p[i].fx) mv.push_back(i); auto sn=[](D x){return round(x*4)/4;}; for(int i:mv) p[i].x=sn(p[i].x),p[i].y=sn(p[i].y); for(int n=0;n<N;n++) if(w[n]>0) tree(n);
 total(); if(secs==0){ D o[4],raw=0; cost(1,o); for(int n=0;n<N;n++) if(w[n]>.2) raw+=len[n]; fprintf(stderr,"as it is: signal length %.0f mm, %g crossings, weighted %.0f\n",raw,o[1],o[0]); return 0; }
 auto t0=chrono::steady_clock::now(); D T=hot,pen=hot<60?90:3,cur=cost(pen),bc=1e18; vector<array<D,3>> bs; long it=0;
 for(;;){ if(it++%256==0){ D e=chrono::duration<D>(chrono::steady_clock::now()-t0).count()/secs; if(e>1) break; T=hot*pow(.12/hot,min(1.,e/.95)); D np=hot<60?90+300*e:3+120*e*e; if(np!=pen) pen=np,total(),cur=cost(pen); }
  D e=T/60; int a=mv[g()%mv.size()],b=-1; Part A=p[a],B; D u=U(); if(u<.5){ D s=max(.5,14*pow(e,.35)); p[a].x=sn(p[a].x+(2*U()-1)*s); p[a].y=sn(p[a].y+(2*U()-1)*s);} else if(u<.65) p[a].r=(p[a].r+1+g()%3)%4; else if(u<.8){ b=mv[g()%mv.size()]; if(b==a) continue; B=p[b]; swap(p[a].x,p[b].x); swap(p[a].y,p[b].y);} else if(u<.9){ int o=mv[g()%mv.size()]; if(o==a) continue; if(g()&1) p[a].x=p[o].x; else p[a].y=p[o].y;} else { int n=of[a].empty()?-1:of[a][g()%of[a].size()]; if(n<0||net[n].size()<2) continue; auto q=net[n][g()%net[n].size()]; if(q.first==a) continue; auto z=at(q.first,q.second); p[a].x=sn(z.first+(2*U()-1)*4); p[a].y=sn(z.second+(2*U()-1)*4); p[a].r=g()%4; }
  static vector<int> ch; ch=of[a]; if(b>=0) for(int n:of[b]) if(find(ch.begin(),ch.end(),n)==ch.end()) ch.push_back(n); D XS=XT,OS=OT; swap(A,p[a]); if(b>=0) swap(B,p[b]); XT-=crossOf(ch); OT-=overOf(a,b); swap(A,p[a]); if(b>=0) swap(B,p[b]); static vector<pair<D,vector<S>>> sv; sv.clear(); for(int n:ch) sv.push_back({len[n],seg[n]}),tree(n);
  XT+=crossOf(ch); OT+=overOf(a,b); D nc=cost(pen); if(nc<=cur||U()<exp((cur-nc)/T)){ cur=nc; if(e<.02){ D o[4]; cost(pen,o); D k=o[0]+3.2*o[1]+2*o[3]+1000*o[2]; if(k<bc){bc=k; bs.clear(); for(auto&q:p) bs.push_back({q.x,q.y,(D)q.r});} } }
  else { XT=XS; OT=OS; p[a]=A; if(b>=0) p[b]=B; for(size_t i=0;i<ch.size();i++) len[ch[i]]=sv[i].first,seg[ch[i]]=sv[i].second; } }
 for(int i=0;i<M;i++) if(!p[i].fx) p[i].x=bs[i][0],p[i].y=bs[i][1],p[i].r=bs[i][2]; for(int n=0;n<N;n++) if(w[n]>0) tree(n); total(); D o[4]; cost(1,o); D raw=0; for(int n=0;n<N;n++) if(w[n]>.2) raw+=len[n];
 fprintf(stderr,"seed %s: score %.1f, weighted %.1f, signal length %.0f mm, %g crossings, overlap %.2f, tidiness %.1f, %ld tries\n",v[2],bc,o[0],raw,o[1],o[2],o[3],it);
 printf("{"); bool first=true; for(auto&q:p) if(!q.fx){ printf("%s\"%s\": [%g, %g, %d]",first?"":",\n ",q.n.c_str(),q.x,q.y,q.r*90); first=false;} printf("}\n"); }
