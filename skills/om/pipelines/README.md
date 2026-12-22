# Pipelines

Each `.md` file here (except this README) is a pipeline in the format described in [../references/pipeline-format.md](../references/pipeline-format.md). `scripts/build.py` lists them in the `om` skill and checks that every stage names an existing skill.

| Pipeline | Use it for |
|---|---|
| [content-engine](content-engine.md) | One article or page from keyword to publish-ready, with schema and promotion |
| [launch](launch.md) | A product, site, shop, clinic or branch going public |
| [local-business](local-business.md) | Maps, calls, WhatsApp, reviews and repeat visits for a place-based business |
| [monthly-loop](monthly-loop.md) | The monthly review: data, what broke, what worked, report, next actions |

To add one, copy the closest pipeline, keep stages to existing skills, put `approve` gates where the user must decide something, and run `python3 scripts/build.py`.
