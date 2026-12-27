# R-CLAUDE-007: running simulations on Google Colab from the command line

**Status:** used by us for simulation batches. Free allowance only.

**Setup.** The tool is the `google-colab-cli` Python package, giving the `colab` command. The owner's login is already on the tournament Mac.

```bash
uv tool install google-colab-cli
```

**A session**

```bash
colab new -s my-job
```
```bash
tar czf - src | colab ssh -s my-job --force -- 'mkdir -p /content/p && cd /content/p && tar xzf - && cmake -S . -B build && cmake --build build -j'
```
```bash
colab exec -s my-job --timeout 86400 -f job.py
```
```bash
colab stop -s my-job
```

**Traps**

| Trap | What to do |
|---|---|
| Jobs started detached over `ssh` look idle, and Colab takes the machine back | Run the work with `colab exec`, inside the notebook kernel |
| Everything on the machine is lost when it ends | Print each result as soon as it is ready and keep it on your side |
| macOS adds extra files to archives | `COPYFILE_DISABLE=1` before `tar` |
| The larger machines are often unavailable (error 503) | Fall back to a plain session |
| Different processor from the Mac | Compare bots by fixed work (rollouts), never by milliseconds |

**Shared allowance.** Check `colab sessions` first, name your session after yourself, stop only your own, and stop it as soon as you finish.
