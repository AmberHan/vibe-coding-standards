# 参与贡献 · Contributing

每次改一个主题，用虚构案例说明要保留的行为、容易漏掉的反例和回退方法。中英文示例的输入和预期结果应一致。请勿提交私人项目资料、实际日志或凭据。

Keep changes focused. Use fictional examples and state the behavior to preserve, a counterexample and a rollback plan. Keep the inputs and expected results consistent across languages. Omit private project materials.

在根目录运行以下离线检查。需要 Python 3.10+ 和 Bash。脚本只做语法检查。

Run the following checks from the root with Python 3.10+ and Bash. The second command checks syntax only.

```sh
python tools/check_docs.py
bash -n templates/verify.sh
git diff --cached --check
```
