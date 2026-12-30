# clips -> page frames
O=/home/user/Epoxy-YYC/studio/elegance/img/film; mkdir -p $O
F=$(command -v ffmpeg || python3 -c "import imageio_ffmpeg as i;print(i.get_ffmpeg_exe())")
one(){ n=$1; rm -rf fr_$n; mkdir fr_$n; rm -f $O/$n*.webp; $F -v error $5 -i gen/$2.mp4 -vf "$4,scale=1440:810:flags=lanczos" -frames:v $3 fr_$n/%03d.png; i=0; for f in fr_$n/*.png; do echo "$f $O/$n$(printf %02d $i).webp"; i=$((i+1)); done | xargs -P 2 -L1 sh -c 'cwebp -quiet -q 62 -m 4 "$0" -o "$1" 2>/dev/null || convert "$0" -quality 62 "$1"'; }
for a in "$@"; do IFS='|' read n c k v <<<"$a"; one $n $c $k "$v" & done; wait; for a in "$@"; do n=${a%%|*}; echo $n $(ls $O/$n*.webp|wc -l) $(cat $O/$n*.webp|wc -c); done
