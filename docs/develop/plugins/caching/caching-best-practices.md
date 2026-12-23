---
sidebar_position: 3
sidebar_label: Rules and gotchas
description: Rules for using iDempiere caches in plug-ins, the common problems with their causes and fixes, and a short checklist.
tags: [development]
applies_to: ">=12"
last_reviewed: 2026-11-28
---
# Caching rules and gotchas

Applies to iDempiere 12 and later. Code for the rules is on [Examples](/docs/develop/plugins/caching/caching-examples).

## Rules

Follow these when you write cache code. Each one prevents a gotcha below.

| Rule | Why |
| --- | --- |
| Use `MCharge.get(ctx, id)`, not `new MCharge(ctx, id, trxName)` | The constructor always queries the database |
| After a miss, read `getResetGeneration()` before the load and store with `putIfNotReset`, or use `computeIfAbsent`. Both need iDempiere 14. For 12 and 13, see the [list example](/docs/develop/plugins/caching/caching-examples#cache-a-list-per-tenant). | A save that commits during the load would leave the old value in the cache |
| Change records through `getCopy(ctx, id, trxName)` | Cached objects are shared and read-only |
| In your own transaction, read with `(ctx, id, trxName)` | The cache cannot see uncommitted data, also in 2Pack |
| Name the cache after its table and key it by the record ID | A save clears entries by table name and record ID |
| If the key is another number, such as a tenant ID, override `reset(int)` | After a save, the cache removes the entry whose key equals the record ID. Saving record 11 would remove the entry of tenant 11 and keep the old one. |
| Make the key unique for the value, for example add the language or the role | One cache serves all users |
| If you cache `null` for a missing record, remove it in `newRecord`. `newRecord` is called only for integer IDs: on other tables, do not cache `null`. | A cached `null` saves queries for a record that does not exist. It never expires, and creating the record does not remove it. |
| Make cached objects read-only: `markImmutable()` for `PO`, unmodifiable lists and maps | `get` returns the cached instance itself. A caller that changes it changes it for every user. |
| Change data with `PO` saves. Use direct SQL only for performance, and then call `CacheMgt.scheduleCacheReset` | Only `PO` saves clear caches |
| Size the cache for the data | A small cache evicts and reloads |
| Keep the cache in the model class of its table | A server sends a reset only for caches it has loaded |
| Cache only data that is read much more often than it changes | A save of an existing record removes the entry whose key is its ID (or its UUID, on a table without an integer ID). A cache whose keys are of another type is cleared completely. A new record removes nothing by default. On a table that changes often, entries are removed before they are reused. |

## Gotchas

What goes wrong in practice, why, and how to fix it. Start from what you see.

| You see | Why | Fix |
| --- | --- | --- |
| `PO is Immutable` | The object came from a cache | Use `getCopy` |
| A new record is not found | The cache reads without your transaction | Read with `(ctx, id, trxName)` |
| A new record is missing from a cached list | `newRecord` does nothing by default | Override `newRecord`. It is called only for integer IDs: for other tables, use the full reset below. |
| A record created after a failed lookup is still not found | The lookup cached `null`, and creating the record does not remove it | Remove the key in `newRecord` (integer IDs only), or do not cache `null` |
| Old value after SQL, even after an hour | Often-read entries never expire | `scheduleCacheReset` after the SQL |
| Old value on another server for a moment | Resets reach other servers later | Read from the database where it matters |
| Server B keeps an old value after a save on server A | No code on server A had created the cache yet, so the save sent no reset | Keep the cache in the model class of its table: a save loads that class, and with it the cache |
| Old value in a cache keyed by a tenant ID or another number | A save removes only the entry whose key equals the record ID | Override `reset(int)`, see the [list example](/docs/develop/plugins/caching/caching-examples#cache-a-list-per-tenant) |
| Stale values on a table without a single integer ID (13 and later) | The reset carries the UUID | Schedule `CacheMgt.scheduleCacheReset(Table_Name, -1, false, get_TrxName())` in `afterSave` and `afterDelete` |
| Old value for a long time after a save, mostly under load (REST, many users) | A load that read the record before the save stored it after the reset. In 12 and 13 an empty cache is not reset at all, so its first load always wins. | In 14, store with `putIfNotReset`. In 12 and 13, see the [list example](/docs/develop/plugins/caching/caching-examples#cache-a-list-per-tenant). |
| Under load, some caches of a table keep old values after a save (12 and 13) | A reset failed with `NoSuchElementException` and stopped before the table's other caches ([IDEMPIERE-7241](https://idempiere.atlassian.net/browse/IDEMPIERE-7241)) | Fixed in 14. Until then, run **Cache Reset**. |
| Data for another language, role or tenant | The key misses something the value depends on | Complete the key |
| `Cache.MaxSize.<table>` does nothing | It needs the cache name | Look it up on the server monitor |
| Lookups reload during an import | Every save resets the table | Suspend resets, see [batch example](/docs/develop/plugins/caching/caching-examples#change-many-records-in-a-batch) |
| Millions of identical queries | Cache bypassed or too small | Use `get`, raise `Cache.MaxSize.<name>` |

## Checklist

Check these before you add a cache and after it goes live.

- [ ] Measured first: the query runs often in `pg_stat_statements`.
- [ ] Core does not cache it already.
- [ ] Every way the data changes clears the cache: saves, SQL, imports, other applications.
- [ ] Tested on `AbstractTestCase`: a second `get` is a hit; after `commit()` and a short wait, `get` returns the new value. See [Testing plug-ins](/docs/develop/testing/testing-plugins).
- [ ] After go-live: hits, misses and heap watched on the server monitor.
