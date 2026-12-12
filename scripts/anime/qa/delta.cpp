// Scan consecutive RGB frames at 320x180. This flags review candidates,
// not artistic defects. No pixels are written to the production film.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iostream>
constexpr int w=320, h=180, N=w*h;
using Frame=std::array<unsigned char,3*N>;
int main(){
    std::ios::sync_with_stdio(false);
    Frame a{},b{};
    int index=0;
    std::cout<<"frame,mae,changed_percent,ink_percent,purple_x\n";
    while(std::cin.read(reinterpret_cast<char*>(b.data()),b.size())){
        int diff=0,changed=0,ink=0,px=0,purple=0;
        for(int i=0;i<N;i++){
            int o=3*i, red=b[o],green=b[o+1],blue=b[o+2];
            int d=std::abs(red-a[o])+std::abs(green-a[o+1])+std::abs(blue-a[o+2]);
            diff+=d;
            changed+=d>3*28;
            ink+=red+green+blue<3*104;
            if(blue-green>15 && red-green>7 && red>128 && blue>150){
                px+=i%w;
                ++purple;
            }
        }
        std::cout<<index<<','<<(index?double(diff)/(3*N):0)<<','
                 <<(index?100.*changed/N:0)<<','<<100.*ink/N<<','
                 <<(purple>160?double(px)/purple:-1)<<'\n';
        a.swap(b);
        ++index;
    }
    return (!index || std::cin.gcount() || !std::cin.eof()) ? 1 : 0;
}
