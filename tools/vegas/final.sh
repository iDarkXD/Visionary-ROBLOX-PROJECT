#!/bin/sh
# The pictures of previews/Las_Vegas, one sheet at a time: sh tools/vegas/final.sh <sheet>. TMP: where the loose pictures go.
cd "$(dirname "$0")/../.."
P=previews/Las_Vegas; mkdir -p "$P" "$TMP"
take() { m=$1; shift; OUT="$TMP" sh tools/vegas/run.sh shots.py "$m" "$@" | grep -v "render  "; }
sheet() { o=$1; c=$2; w=$3; shift 3; sh tools/vegas/run.sh sheets.py "$P/$o" "$c" "$w" "$@" | grep -v Saved; }
export W=${W:-1500} H=${H:-850} SAMPLES=${SAMPLES:-24} LAMPS=${LAMPS:-0.6}
case "$1" in
1) STAGE=1 take build a1:-760,-520,330:-20,0,10:30 a2:640,-420,260:120,0,20:30 a3:-560,-14,40:-300,4,22:26 a4:-150,-34,12:200,30,62:22 a5:100,-20,22:-200,10,30:24 a6:560,330,170:300,20,40:28
   sheet 1_Ciudad.jpg 2 3000 "$TMP/a1.jpg=La ciudad desde el suroeste" "$TMP/a2.jpg=Desde el sureste: Moonlit Reef y sus piscinas" "$TMP/a3.jpg=Entrada por la autopista" "$TMP/a4.jpg=Comet Boulevard hacia las torres y la noria" "$TMP/a5.jpg=El arco de neón, hacia el oeste" "$TMP/a6.jpg=Desde el noreste: Brass Crown y la rotonda";;
2) NIGHT=1 LAMPS=1 take build n1:-560,-14,40:-300,4,22:26 n2:-150,-34,12:200,30,62:22 n3:100,-20,22:-200,10,30:24 n4:330,-110,50:430,10,60:20
   sheet 2_Noche.jpg 2 3000 "$TMP/n1.jpg=Entrada de noche: solo queda parte de los neones" "$TMP/n2.jpg=Comet Boulevard" "$TMP/n3.jpg=El arco" "$TMP/n4.jpg=La gran noria";;
3) take crown "b1:330,-160,60:327,160,110:22" "b2!:327,125,9:327,180,9:18" "b3!:225,160,12:265,140,6:18" "b4!:264,197,44:271,180,41:16" "b5!:253,190,171:330,205,175:18" "b6!:350,163,8:235,199,7:20"
   sheet 3_Brass_Crown.jpg 2 3000 "$TMP/b1.jpg=Brass Crown, hotel de 10 pisos" "$TMP/b2.jpg=Vestíbulo" "$TMP/b3.jpg=Salón de baile" "$TMP/b4.jpg=Una habitación" "$TMP/b5.jpg=El último refugio, bajo la cúpula" "$TMP/b6.jpg=Recepción";;
4) take reef "c1:277,140,50:277,-60,85:20" "c2:470,-450,150:277,-130,62:23" "c3!:277,-54,8:277,-100,7:18" "c4!:365,-60,8:330,-95,5:18" "c5:275,-190,40:320,-240,0:22" "c6!:345,-111,154.6:215,-111,152.5:17"
   sheet 4_Moonlit_Reef.jpg 2 3000 "$TMP/c1.jpg=Moonlit Reef, hotel de 11 pisos" "$TMP/c2.jpg=El lado que se cayó y las piscinas" "$TMP/c3.jpg=Vestíbulo" "$TMP/c4.jpg=Acuario" "$TMP/c5.jpg=Toboganes" "$TMP/c6.jpg=Pasillo de los pisos altos";;
5) take comet "d1:-150,-190,60:-156,100,75:20" "d2:-60,20,210:-156,136,145:26" "d3!:-250,60,10:-215,120,6:16" "d4!:-156,86,142:-156,110,139:14" "d5!:-146,153,27:-149,174,23:14" "d6!:-117,137,8:-64,182,6:16"
   sheet 5_The_Comet.jpg 2 3000 "$TMP/d1.jpg=The Comet, torre redonda con un platillo en la cima" "$TMP/d2.jpg=El platillo desde el aire" "$TMP/d3.jpg=Galaxy Arcade, salón recreativo" "$TMP/d4.jpg=Orbit Soda Lounge, en lo alto" "$TMP/d5.jpg=Una habitación" "$TMP/d6.jpg=Sala de estrellas";;
6) take theatre "e1:39,-140,45:36,70,38:22" "e2!:50,94,30:50,190,14:18" "e3!:40,175,9:44,90,14:18"
   take coyote,bowling,shops "e4:-60,130,50:-90,-60,20:24" "e5!:-160,-55,9:-160,-130,8:16" "e6!:-222,-60,8:-240,-108,5:16" "e7!:-15,-72,8:-30,-160,4:16" "e8!:105,-60,8:85,-90,4:16"
   sheet 6_Teatro_y_salones.jpg 2 3000 "$TMP/e1.jpg=Starfall Theatre" "$TMP/e2.jpg=La sala, con el decorado" "$TMP/e3.jpg=Desde el escenario" "$TMP/e4.jpg=King Coyote, Rolling Thunder y las tiendas" "$TMP/e5.jpg=King Coyote: una calle del oeste llena de juegos" "$TMP/e6.jpg=El saloon de refrescos" "$TMP/e7.jpg=Rolling Thunder, la bolera" "$TMP/e8.jpg=Souvenir City";;
7) take motel "f1:-412,-60,60:-412,120,10:20" "f2!:-415,227,7.5:-434,250,3:15"
   take signs,garage "f3:-440,-330,40:-430,-210,0:20" "f4!:-346,-190,8.5:-375,-230,3:15" "f5!:430,-210,34:474,-246,28:15"
   take diner "f6:-440,60,40:-440,-90,5:26" "f7!:-338,-70,7:-375,-78,3.5:20"
   take streets,wheel "f8:330,-90,50:430,10,50:18"
   sheet 7_Motel_y_alrededores.jpg 2 3000 "$TMP/f1.jpg=Dusty Comet Motel" "$TMP/f2.jpg=Un cuarto del motel" "$TMP/f3.jpg=El cementerio de letreros" "$TMP/f4.jpg=Taller de neones" "$TMP/f5.jpg=Refugio en el estacionamiento" "$TMP/f6.jpg=Cafetería y gasolinera" "$TMP/f7.jpg=Dentro de la cafetería" "$TMP/f8.jpg=The Great Comet, se sube por la escalera del mástil";;
8) take metro "g1:-310,20,16:-345,40,0:20" "g2!:-375,0,-12:-250,10,-14:15" "g3!:-300,28,-35:-400,8,-38:16" "g4!:-300,30,-34:-352,9.5,-37:18"
   sheet 8_Metro.jpg 2 3000 "$TMP/g1.jpg=Una de las cuatro bocas" "$TMP/g2.jpg=Vestíbulo" "$TMP/g3.jpg=Andenes: por aquí llega el túnel de la ciudad principal" "$TMP/g4.jpg=El último tren";;
9) W=2600 H=1500 take build z:0,0,500:0,0,0:o1080
   sheet 9_Plano.jpg 1 2600 "$TMP/z.jpg=Plano. El norte está arriba";;
esac
