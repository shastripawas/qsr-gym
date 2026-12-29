# Contributing

Bug reports, new policies and new store settings are all welcome. For a large
change, please open an issue first.

## Set up

    git clone <your fork>
    cd qsr-gym
    pip install -e ".[dev]"
    pytest

## Before opening a pull request

    ruff check --fix .
    ruff format .
    pytest

- **Changing the store:** edit `tools/build_config.py` and run it. Don't edit
  the CSV files by hand, because the names in them must agree with each other.
- **Adding a menu component, sauce or drink:** update `qsr_gym/catalog.py` too.
- **Adding randomness:** use a generator from `resources["rng"]`, never
  `random` or `np.random` directly. The same seed must give the same day.
- **Waiting for something:** wait on a container's or store's `changed()` event.
  Avoid checking repeatedly with short timeouts.
- **Changing results:** if a change alters scores, say so in the pull request
  and in `CHANGELOG.md`. After a release, it also needs a new environment
  version, such as `QSR-v1`.

Only contribute data you have the right to publish. Don't submit menus, prices
or sales figures from a real business.

Contributions are accepted under the MIT licence.
