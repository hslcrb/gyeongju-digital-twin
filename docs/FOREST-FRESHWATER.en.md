# Freshwater boundaries prevent tree trunks from appearing in the water

[Source](FOREST-FRESHWATER.ko.md) · English · [日本語](FOREST-FRESHWATER.ja.md)

Trees are placed using land-cover cells and randomized positions, so a partly submerged cell could put a tree trunk in the water. The same exclusion runs for near, middle and far camera-distance placements. It is prepared before the water GLB arrives, so trees do not suddenly vanish when the water appears.

```mermaid
flowchart LR
 A["Freshwater triangles from the actual GLB"] --> B["Boundaries and island holes in east/north coordinates"]
 B --> C["Test one coordinate at each tree root"]
 C -->|Verified water| D["Exclude from every distance tier"]
 C -->|Islands, floodplains, or outside the verified area| E["Keep the existing placement"]
```

We use precise sections supplied by the Bomun Lake, Donggung and Wolji, and Seocheon models. In Wolji, two islands from the actual model were subtracted as dry land. A 0.12 m inward guard keeps shoreline mapping errors from removing nearby crowns wholesale. The Namcheon model by Woljeonggyo was excluded because it uses a display rectangle unsuitable for checking individual root positions. This does not affect the Gampo coast.

Of existing candidates, 119/10/1 at Bomun Lake and 27/3/0 at Wolji fell inside the water in the near/middle/far lists, respectively. Lists share candidates; do not add these counts. There were no removal candidates in the verified Seocheon stretch. The four tests, including comparison against vertical GLB rays, run with `node --test tests/forest-freshwater.test.mts`.
