@echo off
cd /d F:\cc\products\ai-legion-skills\skills\promo-film\template
npx remotion still src/index.ts GeoVertical out/qa/g150.png --frame=150 >> out\qa\batch.log 2>&1
npx remotion still src/index.ts GeoVertical out/qa/g300.png --frame=300 >> out\qa\batch.log 2>&1
npx remotion still src/index.ts GeoVertical out/qa/g450.png --frame=450 >> out\qa\batch.log 2>&1
npx remotion still src/index.ts GeoVertical out/qa/g720.png --frame=720 >> out\qa\batch.log 2>&1
npx remotion still src/index.ts GeoVertical out/qa/g860.png --frame=860 >> out\qa\batch.log 2>&1
npx remotion still src/index.ts GeoVertical out/qa/g1010.png --frame=1010 >> out\qa\batch.log 2>&1
npx remotion still src/index.ts GeoVertical out/qa/g1160.png --frame=1160 >> out\qa\batch.log 2>&1
echo BATCH_DONE >> out\qa\batch.log
