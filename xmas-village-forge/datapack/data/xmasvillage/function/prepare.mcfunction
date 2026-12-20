# Встаньте на место, где должен оказаться игрок у южных ворот деревни (на равной снежной местности)
forceload add ~-107 ~-255 ~113 ~-128
forceload add ~-107 ~-127 ~113 ~-35
tellraw @s {"text":"Подождите ~15 секунд, затем: /function xmasvillage:place_here","color":"gold"}
