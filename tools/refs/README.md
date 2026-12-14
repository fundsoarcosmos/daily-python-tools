# 引用键未变，DOI 改指检查

输入两个版本的 Pandoc JSON 正文和 CSL JSON 书目。输出正文中完全相同、可唯一匹配的顶层段落内，引用键不变但 DOI 变更的记录。输入正文应在运行引用处理前导出，如 `pandoc -f markdown -t json old.md -o old.json`。只要有一个改指就返回 1；输入错误返回 2。

```sh
python3 citation_doi_drift.py old.json new.json old-refs.json new-refs.json
python3 -m unittest discover -s . -p 'test_*.py'
```

查重关键词：`pandoc citation drift DOI`、`"citationId" "retarget" "DOI"`、`引用键不变 DOI 改指`。最接近的是 [orcid2bib 的 bibdiff](https://github.com/cdruee/orcid2bib)，它比较两份书目字段，不将结果限定于两份正文中相同的具体引用段落；[CiteKeep](https://github.com/ComDec/citekeep) 比对书目与外部来源。此次检索未找到相同的端到端工作流，不代表全站不存在。
