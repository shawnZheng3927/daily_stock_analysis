# 每日个股 CSV / Daily stock CSV

运行 `python main.py --daily-stock-csv daily_stock_records.csv` 可把成功的个股分析结果写入 CSV。GitHub Actions 在完整分析和仅个股模式启用导出，并在分支上提交有变化的记录。仅大盘复盘和 dry run 不写 CSV。

Run `python main.py --daily-stock-csv daily_stock_records.csv` to export successful stock analyses. GitHub Actions exports in full and stocks-only modes and commits changed records on branches. Market-only and dry runs skip the export.

升级前，将原分支上的 `daily_stock_records.csv` 原样带到新分支。导出保留现有的七列和历史行，从升级起按项目可获取到本轮个股结果的北京时间日期，同日同股保留第一条成功记录。价格列存分析结果的行情快照，价格未知时留空。日期和价格分别需要结合行情交易日与成交规则解释。

Copy the existing `daily_stock_records.csv` from the old branch before enabling the new workflow. The seven columns and historical rows are preserved. New rows keep the first successful result for each stock and Beijing calendar date, using the time when the stock batch returned. Price is the quote snapshot from the analysis and is blank when unavailable. For backtests, use an explicit trading date and execution-price rule.

GitHub Actions 保持单工作流串行写入。本地运行时，同一个 CSV 应由一个进程写入。若 Actions 推送失败，仍可从该次运行上传的报告产物中找回 CSV。分支规则必须允许 Actions 将提交推至目标分支。

GitHub Actions serializes workflow runs. Use one writer per CSV in local runs. If a push fails, retrieve the CSV from the run's report artifact. Branch rules must allow Actions to push the result to the target branch.

在旧分支仍为默认分支时，可从 GitHub Actions 的旧版每日股票分析页面手动选择新版分支。兼容入口转发至新版工作流，定时任务由新版工作流定义，按 GitHub 的默认分支规则触发。

While the old branch is still the default, select the upgrade branch from the existing Daily Stock Analysis workflow in GitHub Actions. The compatibility entry forwards to the upgraded workflow. Scheduled runs follow the GitHub default-branch rule.
