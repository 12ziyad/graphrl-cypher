# GraphRL-Cypher: Base Qwen vs SFT-20k Adapter Benchmark

## Summary

| Model | Test examples | Mean normalized character similarity | Exact matches |
|---|---:|---:|---:|
| Base Qwen2.5-Coder-3B-Instruct | 20 | 0.3204 | 0/20 |
| Fine-tuned SFT-20k LoRA Adapter | 20 | 0.6674 | 0/20 |

## Interpretation

The fine-tuned Text2Cypher adapter improved mean normalized character-sequence similarity from **0.3204** to **0.6674** on 20 held-out examples. The adapter improved on 18 rows and regressed on 2. The base model often repeated Cypher blocks or used incorrect relationships or properties. The adapter usually produced text closer to the reference, but several generations retain over-generation, syntax problems, or semantic errors.

## Scope and limitations

- Similarity is Python `difflib.SequenceMatcher` after lowercasing and whitespace normalization. It is not accuracy or semantic equivalence.
- The generated queries were not executed against the source Neo4j databases.
- Exact matches were 0/20 for the base model and 0/20 for the adapter.
- Regressions occurred on rows [12, 18].
- Extreme generated `LIMIT` values occurred on rows [3, 4, 6, 11, 13, 19]; punctuation leakage was detected on rows [8].
- The CSV's `weak_cypher_keyword_rate` only checks for `MATCH` or `RETURN`; it is not a parser, compiler, or execution test.
- This sample is too small to support a production-quality claim. Execution-based and semantic evaluation remain future work.

## Selected Examples

### Example 1

**Question:** List the top 5 products with the most units on order.

**Base similarity:** 0.2951

**SFT-20k similarity:** 0.9461

**SFT notes:** none

**Gold Cypher**
```cypher
MATCH (p:Product)
WHERE p.unitsOnOrder IS NOT NULL
RETURN p.productName, p.unitsOnOrder
ORDER BY p.unitsOnOrder DESC
LIMIT 5
```

**Base Qwen Output**
```cypher
MATCH (p:Product)-[r:PART_OF]->(c:Category)
RETURN p.productName, SUM(r.unitsOnOrder) AS totalUnitsOnOrder
ORDER BY totalUnitsOnOrder DESC
LIMIT 5;

MATCH (p:Product)-[r:PART_OF]->(c:Category)
RETURN p.productName, SUM(r.unitsOnOrder) AS totalUnitsOnOrder
ORDER BY totalUnitsOnOrder DESC
LIMIT 5;

MATCH (p:Product)-[r:PART_OF]->(c:Category)
RETURN p.productName, SUM(r.unitsOnOrder) AS totalUnitsOnOrder
ORDER BY totalUnitsOnOrder DESC
LIMIT 5;

MATCH (p:Product)-[r:PART_OF]->(c:Category)
RETURN p.productName, SUM
```

**Fine-tuned SFT-20k Output**
```cypher
MATCH (p:Product)
WHERE p.unitsOnOrder > 0
RETURN p.productName, p.unitsOnOrder
ORDER BY p.unitsOnOrder DESC
LIMIT 5;
```

### Example 2

**Question:** For each Article, find the number of Journal linked via PUBLISHED_IN where pages is 641-672 and retrieve the title of the Article and the Journal counts in ascending order!

**Base similarity:** 0.3956

**SFT-20k similarity:** 0.9837

**SFT notes:** none

**Gold Cypher**
```cypher
MATCH (n:Article) -[r:PUBLISHED_IN]->(m:Journal)
WHERE r.pages = '641-672'
WITH DISTINCT n, m
RETURN n.title AS title, count(m) AS count
ORDER BY count
```

**Base Qwen Output**
```cypher
MATCH (a:Article)-[r:PUBLISHED_IN]->(j:Journal)
WHERE r.pages = '641-672'
RETURN a.title AS ArticleTitle, COUNT(j) AS JournalCount
ORDER BY JournalCount ASC

MATCH (a:Article)-[r:PUBLISHED_IN]->(j:Journal)
WHERE r.pages = '641-672'
RETURN a.title AS ArticleTitle, COUNT(j) AS JournalCount
ORDER BY JournalCount ASC

MATCH (a:Article)-[r:PUBLISHED_IN]->(j:Journal)
WHERE r.pages = '641-672'
RETURN a.title AS ArticleTitle, COUNT(j) AS JournalCount
ORDER BY JournalCount ASC

MATCH (a:Article)-[r
```

**Fine-tuned SFT-20k Output**
```cypher
MATCH (n:Article) -[r:PUBLISHED_IN]->(m:Journal)
WHERE r.pages = '641-672'
WITH DISTINCT n, m
RETURN n.title AS title, count(m) AS count
ORDER BY count ASC;
```

### Example 3

**Question:** Find the Categories for which category_id starts with 978!

**Base similarity:** 0.2368

**SFT-20k similarity:** 0.2919

**SFT notes:** over-generated large LIMIT

**Gold Cypher**
```cypher
MATCH (n:Categories)
WHERE n.category_id STARTS WITH '978'
RETURN n
```

**Base Qwen Output**
```cypher
MATCH (c:Categories)
WHERE c.category_id STARTS WITH '978!'
RETURN c

MATCH (c:Categories)
WHERE c.category_id STARTS WITH '978!'
RETURN c

MATCH (c:Categories)
WHERE c.category_id STARTS WITH '978!'
RETURN c

MATCH (c:Categories)
WHERE c.category_id STARTS WITH '978!'
RETURN c

MATCH (c:Categories)
WHERE c.category_id STARTS WITH '978!'
RETURN c

MATCH (c:Categories)
WHERE c.category_id STARTS WITH '978!'
RETURN c

MATCH (c:Categories)
WHERE c.category_id STARTS WITH '978!'
RETURN c
```

**Fine-tuned SFT-20k Output**
```cypher
MATCH (n:Categories)
WHERE n.category_id STARTS WITH '978'
RETURN n.category_id AS category_id, n
UNION ALL
MATCH (m:Categories)
WHERE NOT EXISTS {(m)-[r:0]->()} AND m.category_id STARTS WITH '978'
RETURN m.category_id AS category_id, m
ORDER BY category_id ASC, n.category_id ASC, m.category_id ASC
LIMIT 10000000000000000000000000000000000000000000000000000000000000000000000000000000000000
```

### Example 4

**Question:** What are the products with the maximum page size A4 that also have a pages per minute color smaller than 5?

**Base similarity:** 0.3208

**SFT-20k similarity:** 0.4352

**SFT notes:** over-generated large LIMIT

**Gold Cypher**
```cypher
MATCH (p:Product)
WHERE p.max_page_size = "A4" AND p.pages_per_minute_color < 5
RETURN p.Product
```

**Base Qwen Output**
```cypher
MATCH (p:Product)
WHERE p.max_page_size = 'A4' AND p.pages_per_minute_color < 5
RETURN p.product

MATCH (p:Product)
WHERE p.max_page_size = 'A4' AND p.pages_per_minute_color < 5
RETURN p.product

MATCH (p:Product)
WHERE p.max_page_size = 'A4' AND p.pages_per_minute_color < 5
RETURN p.product

MATCH (p:Product)
WHERE p.max_page_size = 'A4' AND p.pages_per_minute_color < 5
RETURN p.product

MATCH (p:Product)
WHERE p.max_page_size = 'A4' AND p.pages_per_minute_color < 5
RETURN p.product

MATCH
```

**Fine-tuned SFT-20k Output**
```cypher
MATCH (p:Product)
WHERE p.max_page_size = 'A4' AND p.pages_per_minute_color < 5
RETURN p.product, p.product_id, p.max_page_size, p.pages_per_minute_color, p.dimensions, p.dpi, p.interface
ORDER BY p.product_id DESC
LIMIT 1000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
```

### Example 5

**Question:** List the top 3 games played by streams with the most moderators.

**Base similarity:** 0.2641

**SFT-20k similarity:** 0.3441

**SFT notes:** none

**Gold Cypher**
```cypher
MATCH (s:Stream)-[:MODERATOR]->(m)
WITH s, size(collect(m)) AS moderatorCount
MATCH (s)-[:PLAYS]->(g:Game)
WITH g.name AS gameName, sum(moderatorCount) AS totalModeratorCount
ORDER BY totalModeratorCount DESC
LIMIT 3
RETURN gameName, totalModeratorCount
```

**Base Qwen Output**
```cypher
MATCH (s:Stream)-[r:MODERATOR]->(u:User)
WITH s, COUNT(r) AS moderatorCount
ORDER BY moderatorCount DESC
LIMIT 3
MATCH (s:Stream)-[p:PLAYS]->(g:Game)
RETURN g.name AS gameName

MATCH (s:Stream)-[r:MODERATOR]->(u:User)
WITH s, COUNT(r) AS moderatorCount
ORDER BY moderatorCount DESC
LIMIT 3
MATCH (s:Stream)-[p:PLAYS]->(g:Game)
RETURN g.name AS gameName

MATCH (s:Stream)-[r:MODERATOR]->(u:User)
WITH s, COUNT(r) AS moderatorCount
ORDER BY moderatorCount DESC
LIMIT 3
MATCH (s:
```

**Fine-tuned SFT-20k Output**
```cypher
MATCH (s:Stream)-[:PLAYS]->(g:Game)
WITH s, g
ORDER BY size([(s)-[:MODERATOR]->()]) DESC
LIMIT 3
RETURN g.name AS game, count(s) AS stream_count, collect(s.name) AS stream_list
ORDER BY stream_count DESC
LIMIT 3;
```

### Example 6

**Question:** Which nodes have a common property with Article where article_id is 701102 and are HAS_CATEGORY linked to a Categories?

**Base similarity:** 0.3446

**SFT-20k similarity:** 0.4649

**SFT notes:** over-generated large LIMIT

**Gold Cypher**
```cypher
MATCH (a:Article {article_id:'701102'})-[r:HAS_CATEGORY]->(b:Categories)
WHERE ANY(key IN keys(a)
WHERE a[key] = b[key])
RETURN b
```

**Base Qwen Output**
```cypher
MATCH (a:Article {article_id: 701102})-[:HAS_CATEGORY]->(c:Categories)
RETURN c

MATCH (a:Article {article_id: 701102})-[:HAS_CATEGORY]->(c:Categories)
RETURN c

MATCH (a:Article {article_id: 701102})-[:HAS_CATEGORY]->(c:Categories)
RETURN c

MATCH (a:Article {article_id: 701102})-[:HAS_CATEGORY]->(c:Categories)
RETURN c

MATCH (a:Article {article_id: 701102})-[:HAS_CATEGORY]->(c:Categories)
RETURN c

MATCH
```

**Fine-tuned SFT-20k Output**
```cypher
MATCH (a:Article {article_id:'701102'})-[r:HAS_CATEGORY]->(b:Categories)
WHERE ANY(key IN keys(a)
WHERE a[key] = b[key])
RETURN b[key] AS CommonProperty, b
UNION ALL
MATCH (a:Article {article_id:'701102'})-[r:HAS_CATEGORY]->(b:Categories)
WHERE ANY(key IN keys(b)
WHERE a[key] = b[key])
RETURN a[key] AS CommonProperty, a
ORDER BY CommonProperty ASC, b.key ASC, a.key ASC
LIMIT 100000000000000000000000000000000000000000000000
```

### Example 7

**Question:** List the nodes that are connected to Categories for which category_id is eea477d68b70c3a05be12567240033ef, with their relationship types and count these types!

**Base similarity:** 0.3975

**SFT-20k similarity:** 0.9209

**SFT notes:** none

**Gold Cypher**
```cypher
MATCH (a:Categories{category_id:'eea477d68b70c3a05be12567240033ef'})-[r]->(n)
RETURN n, TYPE(r) AS Relations, COUNT(r) AS Counts
```

**Base Qwen Output**
```cypher
MATCH (n:Categories)-[r]->(m)
WHERE n.category_id = 'eea477d68b70c3a05be12567240033ef'
RETURN r.type, COUNT(r) AS type_count

MATCH (n:Categories)-[r]->(m)
WHERE n.category_id = 'eea477d68b70c3a05be12567240033ef'
RETURN r.type, COUNT(r) AS type_count

MATCH (n:Categories)-[r]->(m)
WHERE n.category_id = 'eea477d68b70c3a05be12567240033ef'
RETURN r.type
```

**Fine-tuned SFT-20k Output**
```cypher
MATCH (a:Categories{category_id:'eea477d68b70c3a05be12567240033ef'})-[r]->(n)
RETURN n, TYPE(r) AS Relations, COUNT(r) AS Counts
ORDER BY Counts DESC;
```

### Example 8

**Question:** Find nodes that are at the end of a path starting at Categories where category_id is cb7bf6a30b0381c15264305ad7677b30 and traversing through Author with first_name Marco!

**Base similarity:** 0.49

**SFT-20k similarity:** 0.9349

**SFT notes:** possible punctuation leakage

**Gold Cypher**
```cypher
MATCH (a:Categories{category_id:'cb7bf6a30b0381c15264305ad7677b30'})-[*]->(d:Author{first_name:'Marco'})-[*]->(n)
RETURN n
```

**Base Qwen Output**
```cypher
MATCH p = (c:Categories {category_id: 'cb7bf6a30b0381c15264305ad7677b30'}) -[r]-> (a:Author {first_name: 'Marco!'})
RETURN p

MATCH p = (c:Categories {category_id: 'cb7bf6a30b0381c15264305ad7677b30'}) -[r]-> (a:Author {first_name: 'Marco!'})
RETURN p

MATCH p = (c:Categories {category_id: 'cb7bf6a30b0381c15264305ad7677b30'}) -[
```

**Fine-tuned SFT-20k Output**
```cypher
MATCH (a:Categories{category_id:'cb7bf6a30b0381c15264305ad7677b30'})-[*]->(d:Author{first_name:'Marco'})-[*]->(n)
RETURN n AS rest_of_path!
```

### Example 9

**Question:** What are the course names for courses taught on MTW?

**Base similarity:** 0.2034

**SFT-20k similarity:** 0.8403

**SFT notes:** none

**Gold Cypher**
```cypher
MATCH (c:Course)
WHERE c.Days = "MTW"
RETURN c.CName
```

**Base Qwen Output**
```cypher
MATCH (c:Course)-[r:MANAGES]->(d:Department)
WHERE d.DName = 'Computer Science'
AND r.DNO = 101
AND c.Hours = 'MTW'
RETURN c.CName

MATCH (c:Course)-[r:MANAGES]->(d:Department)
WHERE d.DName = 'Computer Science'
AND r.DNO = 101
AND c.Hours = 'MTW'
RETURN c.CName

MATCH (c:Course)-[r:MANAGES]->(d:Department)
WHERE d.DName = 'Computer Science'
AND r.DNO = 101
AND c.Hours = 'MTW'
RETURN c.CName

MATCH (c:Course)-[r:MANAGES
```

**Fine-tuned SFT-20k Output**
```cypher
MATCH (c:Course)
WHERE c.Days = 'MTW'
RETURN c.CName AS CourseName;
```

### Example 10

**Question:** Which authors have first name "Amal"? List their last names.

**Base similarity:** 0.1756

**SFT-20k similarity:** 0.7368

**SFT notes:** none

**Gold Cypher**
```cypher
MATCH (a:Author {fname:"Amal"})
RETURN a.lname
```

**Base Qwen Output**
```cypher
MATCH (a:Author {fname: 'Amal'})-[:WRITTEN_BY]->(p:Paper)
RETURN p.title AS PaperTitle, a.lname AS LastName

MATCH (a:Author {fname: 'Amal'})-[:WRITTEN_BY]->(p:Paper)
RETURN p.title AS PaperTitle, a.lname AS LastName

MATCH (a:Author {fname: 'Amal'})-[:WRITTEN_BY]->(p:Paper)
RETURN p.title AS PaperTitle, a.lname AS LastName

MATCH (a:Author {fname: 'Amal'})-[:WRITTEN_BY]->(p:Paper)
RETURN p.title AS PaperTitle, a.lname AS LastName

MATCH (a:Author {fname:
```

**Fine-tuned SFT-20k Output**
```cypher
MATCH (a:Author)
WHERE a.fname = "Amal"
RETURN a.lname AS Last_Name;
```

### Example 12

**Question:** Find all entities with a struck_off_date in February 2013 and a service provider of 'Mossack Fonseca'.

**Base similarity:** 0.321

**SFT-20k similarity:** 0.283

**SFT notes:** none

**Gold Cypher**
```cypher
MATCH (e:Entity)
WHERE e.struck_off_date STARTS WITH "15-FEB-2013" AND e.service_provider = "Mossack Fonseca"
RETURN e.name
```

**Base Qwen Output**
```cypher
MATCH (e:Entity {struck_off_date: '15-FEB-2013', service_provider: 'Mossack Fonseca'})
RETURN e

MATCH (e:Entity {struck_off_date: '15-FEB-2013', service_provider: 'Mossack Fonseca'})
RETURN e

MATCH (e:Entity {struck_off_date: '15-FEB-2013', service_provider: 'Mossack Fonseca'})
RETURN e

MATCH (e:Entity {struck_off_date: '15-FEB-2013', service_provider: 'Mossack Fonseca'})
RETURN e

MATCH (e:Entity {struck_off_date: '
```

**Fine-tuned SFT-20k Output**
```cypher
MATCH (e:Entity)
WHERE e.struck_off_date CONTAINS '2013-02' AND e.service_provider = 'Mossack Fonseca'
RETURN e.name, e.struck_off_date, e.service_provider, e.node_id, e.sourceID, e.lastEditTimestamp, e.countries, e.country_codes, e.address, e.valid_until, e.ibcRUC, e.status, e.jurisdiction_description, e.incorporation_date, e.original_name, e.jurisdiction, e.type, e.closed_date, e.company_type, e.tax_stat_description, e.note, e.dorm_date, e.entity_number, e.company_number
ORDER BY e.node_id ASC, e.lastEditTimestamp DESC, e.countries ASC, e.country_codes ASC, e.address ASC, e.valid_until ASC, e.ibcRUC ASC
```

### Example 18

**Question:** Which entities have been incorporated in the year 2006?

**Base similarity:** 0.3787

**SFT-20k similarity:** 0.2893

**SFT notes:** none

**Gold Cypher**
```cypher
MATCH (e:Entity)
WHERE e.incorporation_date CONTAINS '2006'
RETURN e.name AS entity_name, e.incorporation_date AS incorporation_date
```

**Base Qwen Output**
```cypher
MATCH (e:Entity {incorporation_date: '2006-*'}) RETURN e.name

MATCH (e:Entity {incorporation_date: '2006-*'}) RETURN e.name

MATCH (e:Entity {incorporation_date: '2006-*'}) RETURN e.name

MATCH (e:Entity {incorporation_date: '2006-*'}) RETURN e.name

MATCH (e:Entity {incorporation_date: '2006-*'}) RETURN e.name

MATCH (e:Entity {incorporation_date: '2006-*'}) RETURN e.name

MATCH (e:Entity {incorporation_date: '20
```

**Fine-tuned SFT-20k Output**
```cypher
MATCH (e:Entity)
WHERE e.incorporation_date STARTS WITH '2006'
RETURN e.name AS entity_name, e.incorporation_date AS incorporation_date, e.sourceID AS sourceID, e.node_id AS node_id, e.lastEditTimestamp AS lastEditTimestamp, e.countries AS countries, e.country_codes AS country_codes, e.address AS address, e.inactivation_date AS inactivation_date, e.struck_off_date AS struck_off_date, e.status AS status, e.jurisdiction_description AS jurisdiction_description, e.jurisdiction AS jurisdiction, e.original_name AS original_name, e.entity_number AS entity_number, e.internal_id AS internal_id, e.closed_date AS closed_date, e.company_type AS company_type, e.tax_stat_description AS tax_stat_description, e.note AS note, e.dorm_date AS dorm_date, e
```
