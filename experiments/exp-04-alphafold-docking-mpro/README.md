# Exp-04: AlphaFold 構造予測と分子ドッキングによる SARS-CoV-2 Mpro 阻害薬の合理的設計

## 概要
SARS-CoV-2 Main Protease (Mpro / 3CLpro) の AlphaFold 予測構造と
実験構造 (PDB: 7BQY) を比較し、FDA 承認薬ライブラリの
仮想スクリーニングでリポジショニング候補を同定する。

## 使用スキル
- `scientific-alphafold-structures` — AlphaFold DB 構造取得・pLDDT
- `scientific-molecular-docking` — 分子ドッキングシミュレーション
- `scientific-protein-structure-analysis` — PDB 構造品質評価
- `scientific-drug-repurposing` — FDA 承認薬スクリーニング
- `scientific-cheminformatics` — 分子記述子・Tanimoto 類似度

## パイプライン
```
Step 1: UniProt API → Mpro 配列・機能アノテーション
Step 2: AlphaFold DB API → 3D 構造予測 + pLDDT
Step 3: RCSB PDB API → 実験構造 (7BQY) + メタデータ
Step 4: PDBe API → リガンド結合部位アノテーション
Step 5: 活性部位解析 → ポケット特性評価
Step 6: FDA 承認薬ライブラリ → 分子記述子計算
Step 7: 仮想ドッキング → Vina-like スコアリング
Step 8: 可視化 → 7 Figure
```

## 実行方法
```bash
pip install -r requirements.txt
python run_experiment.py
```

## 出力
- `results/` — CSV・JSON 結果ファイル
- `figures/` — PNG 可視化 (7 枚)
- `structures/` — PDB 構造ファイル
