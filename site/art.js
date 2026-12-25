// Pixel skyline, drawn on a fixed grid so the skyline stays sharp at any width.
const canvas = document.querySelector('canvas')
const ctx = canvas.getContext('2d')
function box(x,y,w,h,color) {
  ctx.fillStyle=color
  ctx.fillRect(x,y,w,h)
}
let seed=730
const random = n => (seed=seed*16807%2147483647)%n
const sky = ctx.createLinearGradient(0,0,0,60)
sky.addColorStop(0,'#9ac9ff')
sky.addColorStop(1,'#e0f2ff')
box(0,0,320,60,sky)
function cloud(x,y,w) {
  for (let i=0;i<w;i+=4) {
    let h=Math.floor(Math.sin(Math.PI*i/w)*5)+random(4)+1
    box(x+i,y-h,5,h,'#f4fbff')
    box(x+i,y-1-random(2),5,3,'#d7edff')
  }
  box(x-4,y, w+10,1,'#f4fbff')
}
for(const c of [[119,17,32],[175,9,25],[220,23,33],[289,13,23],[146,32,43],[198,25,15],[270,34,40],[77,44,45]]) cloud(...c)
for (const x of [167,177,204,290]) {
  const y=random(17)+6
  box(x,y,1,1,'#405c94')
  box(x+1,y+1,1,1,'#405c94')
  box(x+2,y,1,1,'#405c94')
}
for(let i=0;i<2;i++){
  let x=58
  while(x<320){
    const w=random(10)+5
    const h=random(i?16:19)+ (i?5:11)
    const y=61-h+Math.max(0,Math.floor((154-x)/4))
    const main=i?'#6795d5':'#a2c3f2', shade=i?'#517bc4':'#8db1eb'
    box(x,y,w,h,main)
    box(x+w-3,y,3,h,shade)
    if(random(2)) box(x+2,y-2,3,2,shade)
    for(let a=x+1;a<x+w-3;a+=3) for(let b=y+2;b<58;b+=3)
      if(random(4)) box(a,b,2,1,i?'#accffa':'#c4ddff')
    x+=w+random(3)
  }
}
// Radio mast
box(194,15,1,24,'#5b79bd')
box(193,24,3,18,'#829cdd')
box(192,22,5,4,'#5272b3')
box(191,23,7,2,'#6991d8')
box(193,17,3,4,'#e1efff')
box(193,18,3,1,'#f08b8b')
box(194,13,1,3,'#f86976')
for(let x=100;x<320;x+=3){
  const y=49+random(6)+Math.max(0,Math.floor((166-x)/6))
  box(x,y,6,15,'#35668b')
  box(x,y-1,4,5,'#3fa398')
  box(x+1,y-2,3,2,'#79c694')
  box(x+random(5),y+3,2,1,'#68bba4')
}
const ink='#232343'
for (let j=0;j<2;j++) {
  for(let x=275;x<322;x++) {
    const y=Math.floor(19+(x-304)*-.13-(x-304)**2*.006+j*3)
    box(x,y,1,1,ink)
  }
}
box(304,12,2,40,ink)
box(300,16,10,1,ink)
box(301,14,1,2,ink)
box(308,14,1,2,ink)
box(303,23,4,4,'#434376')
box(181,54,139,6,ink)
box(181,55,139,2,'#9087d8')
box(185,58,135,2,'#484583')
for(let i=196;i<320;i+=14) box(i,55,1,2,ink)
const colors={k:ink,o:'#f9a448',y:'#ffcd69',w:'#fff7e8',s:'#f0d7bb',r:'#ee8260',
  b:'#5244ac',p:'#8170ed',l:'#afa5ff',d:'#393760',h:'#dee4ff',g:'#969ecc',t:'#ec6887'}
function pixel(x,y,lines){
  lines.trim().split('\n').forEach((line,j)=>[...line.trim()].forEach((key,i)=>{
    if(colors[key]) box(x+i,y+j,1,1,colors[key])
  }))
}
// Curled tail and hoodie
pixel(268,36,`
       .......kkkkkkkk
       .....kkwwwwwwwwkk
       ....kwwwwwwwwwwwk
       ...kwwwwooooowwwwk
       ...kwwwooyyyoowwwk
       ...kowoookkkkoyyok
       ...koyook...kooyok
       ....koook...kooook
       .....kkkk..kooyok
       ..........kooyook
       .........kooyook
       ......kkkooyoook
       ....kkoyyyooook
       ..kkyyyooooook
       .kyyoooooookk
       .kkkkkkkkkk
`)
pixel(238,34,`
       ........kkkkkkkkkkkkkkkkkkk
       ......kkllllpppppppppppplllkk
       .....klplllllppppppppppppppllk
       ....klpppppppppppppppppppppplk
       ...klppbbpppppppppppppppppppbk
       ...kbbbppbbbbbbbbbbbbbbbbbbbk
       ....kkkpppppppppppppppppppkk
       ....kppplppppppppppbbppppppbk
       ...kppplppppppppppbbpppppppbk
       ..kppplppppppppppbbpppppppppbk
       .kppppppppppppppbbppppppppppbk
       kppppppppppppppkbpppppppppppbk
       kbbpppppppppppkbppppppppppppbk
       kbbpppppppppppkbppppppppppppbk
       kbbbppppppppppkbbbbbbbbbbbbbbk
       kbbbppppppppppkbbbbbbbbbbbbbbk
       kbbbbbbbbbbbbbbbbbbbbbbbbbbbk
       kbbbbbbbbbbbbbbbbbbbbbbbbbbbk
       kkkkkkkkkkkkkkkkkkkkkkkkkkkkk
`)
// Headphones and ears
pixel(232,5,`
       ................kkkkkkkkkkkk
       .............kkkddddddddddddkkk
       ......kkk..kkddllllllllllllldddkk...kkk
       .....kyyykkddlkkkkkkkkkkkkkkkllddkkkyyk
       .....kyyyykdkk...............kkldkyyyyk
       ....kyyyyyyk...................kkyyyyoyk
       ....kyooyyyykkkkkkkkkkkkkkkkkkkyyyyoook
       ....kyorrooyyyyyyyyyyyyyyyyyyyyyyyorrok
       ....kyorrryyyyyyyyyyyyyyyyyyyyyyyorrrok
       ....kyorroyyyyyyyyyyyyyyyyyyyyyyyorrrok
       ....kyooyyyyyyyyyyyyyyyyyyyyyyyyyyooook
       ....koyyyyyyyyyyyyyyyyyyyyyyyyyyyyyooook
       ...koyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyookk
       ..koyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyookdk
       ..kyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyoookdk
       .kyyyyyywwwyyyyyyyyywwwyyyyyyyyyyyoookkkk
       .kyyyyywwwwyyyyyyyyywwwwyyyyyyyyyookkdddk
       kyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyokdllllkk
       kyyyyyyykkkyyyyyyyyyykkkyyyyyyyyokdlpppppdk
       koyyyyyykwkyyyyyyyyyykwkyyyyyyyyokdppbbppdk
       koyyyyyykkkyyyyyyyyyykkkyyyyyyyyokdpbbbbpdk
       kowwwyyykkkyywwwwyyyykkkyyywwwwwokdpbllbpdk
       kwwwrryyyyywwwwwwwwyyyyyrrrwwwwwskdpbllbpdk
       kwwrrrrwwwwwkkkkkkwwwwwrrrrrwwwwskdpbbbbpdk
       kwwwwwwwwwwwkkkkkkwwwwwwwwwwwwwwskdppbbppdk
       kwwwwwwwwwwwwkkkkwwwwwwwwwwwwwwwsskdlpppdk
       .kwwwwwwwwwwwwkkwwwwwwwwwwwwwwwwsskkddddk
       .kwwwwwwwwkwwwkkwwwkwwwwwwwwwwwsssskkkkk
       ..kwwwwwwwwkkkkkkkkwwwwwwwwwwwsssssk
       ...kwwwwwwwwwwkkttkwwwwwwwwwwsssssk
       ....kkwwwwwwwwktttkwwwwwwwsssssskk
       ......kkkwwwwwkkkkwwwwwsssssskkk
       .........kkkwwwwwwsssssssskkk
       ............kkkkkkkkkkkkkk
`)
// Laptop
for(let i=0;i<18;i++) {
  const x=214+Math.floor(i/3)
  box(x,35+i,30,1,ink)
  if(i>0) {
    box(x+1,35+i,27,1,i===1?'#f9faff':'#c3cbee')
    box(x+28,35+i,1,1,'#747fb7')
    if (i<14) box(x+1,35+i,15-i,1,'#dce5ff')
  }
}
box(220,51,40,1,ink)
box(221,52,38,1,'#9194bf')
box(221,53,38,1,ink)
pixel(228,41,`
      ...pp.
      .p.pp.p
      .p....p
      ...pp..
      ..pppp.
      .pppppp
      .pppppp
`)
for(const [x,y] of [[211,19],[287,28],[222,9],[158,25]]) {
  box(x,y,1,5,'white')
  box(x-2,y+2,5,1,'white')
  box(x-1,y+1,3,3,'white')
}
