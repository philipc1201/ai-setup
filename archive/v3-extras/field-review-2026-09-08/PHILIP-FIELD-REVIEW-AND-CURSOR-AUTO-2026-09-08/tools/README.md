# 可選：重現附檔3.2參考碼探針

不需要為了閱讀review執行此工具。整合agent可在隔離/受信任測試環境執行：

```text
python -B tools/reference_probes.py --system <解壓3.2.0>/system --output <scratch>/probe-results.json
```

只用Python標準庫及該參考套件；建立可棄fixture，不寫真實home、不呼叫models、不下載來源。輸出8個探針的actual結果；exit0只表示probe run完成，必須讀unmet_expectations，不能當targetPASS。

P03是Linux上的大小寫predicate測試，不是Windows原生junction／大小寫繞過驗證。P04/P05是底層authorizer consumer，不是執行付費model或完整原生CLI。

本工具使用labelled fixture license；不替任何真實upstream提供授權。不要將fixture receipt匯入production。
