import pykx as kx

# ================= STEP 1: Load the .txt (comma-delimited, header: name,quantity) =================
# `:inventory.txt is a q file handle (we run from the day02 folder)
kx.q('inventory: ("SJ"; enlist ",") 0: `:inventory.txt')



print("=== STEP 1: LOADED INVENTORY ===")
print(kx.q('inventory'))

# ================= STEP 2: Add perishable flag (1b / 0b) =================
kx.q('perishables: `apples`bread`milk`carrots`eggs`yogurt`cheese`lettuce`tomatoes`grapes`banana')
kx.q('inventory: update perishable: name in perishables from inventory')

print("\n=== STEP 2: WITH PERISHABLE FLAG ===")
print(kx.q('inventory'))

# ================= STEP 3: Clean inventory =================
# 3a. Remove expired (quantity <= 0)
kx.q('inventory: select from inventory where quantity > 0')

# 3b. Group duplicates (sum quantities)
kx.q('''
inventory: 0! select quantity: sum quantity, perishable: first perishable
  by name from inventory
''')

print("\n=== STEP 3: CLEANED (no expired, duplicates summed) ===")
print(kx.q('inventory'))

# ================= STEP 4: Update & replenish =================
# banana +5, rice +10, chocolate +3
kx.q('updates: ([] name:`banana`rice`chocolate; add:5 10 3)')

kx.q('''
{
  idx: exec name from updates;
  adds: exec add from updates;
  i: 0;
  while[i < count idx;
    f: idx i; a: adds i;
    $[f in exec name from inventory;
        inventory:: update quantity: quantity + a from inventory where name = f;
        inventory:: inventory upsert (f; a; f in perishables)
    ];
    i+: 1;
  ];
 }[]
''')



print("\n=== STEP 4: FINAL INVENTORY ===")
print(kx.q('inventory'))

# ================= QUIZ ANSWERS =================
print("\n================ DAY 2 QUIZ ANSWERS ================\n")

print("Q1 - Unique food types remaining:")
print(kx.q('count distinct exec name from inventory'))

print("\nQ2 - Total quantity of PERISHABLE items:")
print(kx.q('sum exec quantity from inventory where perishable'))
