# Ставит деревню так, чтобы вы стояли в 38 блоках к югу от её ворот
execute at @s run place template xmasvillage:xmas_village ~-107 ~-4 ~-255
setworldspawn ~ ~ ~
tellraw @s {"text":"Деревня установлена. Идите на север по дороге.","color":"green"}
