# 碑背上的二十四万文

**杭州嘉庆九年疏浚工程的捐资与记文校读**　·　Anatole Zhou　·　Project Chronicle v1.0　·　2026-12-26

[两页图解](hangzhou-1804.pdf)　·　[离线交互版](hangzhou-1804.html)　·　[逐栏金额与定位](ledger.csv)　·　[三种印本与页码](evidence.json)　·　[复核程序](verify.py)

阮元写杭州疏浚工程，记下银“四千八百餘兩”。[杭州碑林的藏品介绍](https://kmbl.hzwbzx.cn/stele/view?id=50)列出捐银 4,562 两。为什么两个数字看似差了两百多两？

**图碑背面还有一笔单列的捐钱。** 逐栏读[馆方第二张大图](https://kmbl.hzwbzx.cn/upfile/2022/10/28/big1666937613R5ZE.png)，十三栏捐银合计 **4,562 两 3 钱 1 分**。右起第三栏下段另有 **240,000 文**。两项分别与左边的合计相符。把钱文折银有可能解释这个差距，实际折率和两份记录的涵盖范围仍待查。

> **Hangzhou, 1804–05.** A column-by-column reading of the reverse of a hydraulic map stele yields 4,562.31 taels of silver and a separate 240,000 wen. The illustrated reader links these amounts to their locations and tests a possible explanation for the wording in Ruan Yuan’s account. The exchange rate remains unknown. AI assisted with source retrieval, visual reading, code and checks. Independent human review is welcome.

## 对照图碑，三步复算

1. 在[馆方目录](https://kmbl.hzwbzx.cn/stele/view?id=50)选择第二张图。看右半部，按“捐銀”所在栏从右向左数。第一栏的尾数为一钱五分六厘，第十栏为一钱五分四厘。银重按两、钱、分、厘十进位，两项尾数合计 0.310 两。
2. 右起第三栏的 200 两下方另起“捐錢”，金额读为“二百四十千文”。这里按千文计，故为 240,000 文。第三栏只标位置，未据此认定捐款人。第十、十一栏有斑痕，建议复看。没有给十三栏强配姓名。
3. 核对左侧两栏。一栏汇总银，另一栏汇总钱。**不要把汇总当成新的捐款。** 整数两部分相加得 4,562，连同尾数得 4,562.31。银重中的“钱”和以“文”计的钱须分开处理。馆方简介只列整两，不能据此判定简介有误。

| 银额右起栏次 | 银两读数 | 小计（两） |
|---|---|---:|
| 01–05 | 262.156、300、200、500、60 | 1,322.156 |
| 06–09 | 100、100、100、100 | 400 |
| 10–13 | 540.154、1,000、300、1,000 | 2,840.154 |
| 合计 | 另有钱 240,000 文，未折入 | **4,562.310** |

### 什么时候能超过 4,800 两？

假设捐资范围一致、钱文全数折银、无其他扣项，令每两所折文数为正数 *r*。总额为 4,562.31 ＋ 240,000 ÷ *r* 两。按“餘”表示严格超过来检验下限，须有 *r* ＜ 8,000,000 / 7,923，约为 1,009.71854 文／两。

| 假设每两折文数 | 试算银两 | 是否超过 4,800 两 |
|---:|---:|---|
| 1,000 | 4,802.310 | 是 |
| 1,009 | 4,800.169 | 是 |
| 1,010 | 4,799.934 | 否 |

以上是灵敏度试算。清代银钱兑价有变动，见胡岳峰[《灾疫与钱价》第一节](https://www.qinghistory.cn/c/434/434914.shtml)。尚未找到本工程的折价条款、收支簿或结算单。记文与题名也可能采用不同的统计范围或结算时间。不能由这一近似吻合倒推实际折率、实收实支或账款差错。

## 一处可复核的转录问题，一处应保留的分歧

阮元《揅經室集》三集卷四〈嘉慶九年重濬杭城水利記〉题年为 1804，篇末[记于嘉庆十年上元日](https://zh.wikisource.org/wiki/Page:Sibu_Congkan1867-阮元-揅經室集-20-11.djvu/9)，即 1805 年。图碑正面是图，背面是题名。[两石著录](https://m.dushu.com/guoxue/108398/1169615.html)另述单面记文碑。下面校的是印本，记文原碑字形尚待核验。

| 位置 | 四部丛刊影本（文件页） | 文选楼本（文件页） | 商务本（印页） |
|---|---|---|---|
| 入城水路 | [湧金旱門 · 5](https://zh.wikisource.org/wiki/Page:Sibu_Congkan1867-阮元-揅經室集-20-11.djvu/5) | [同 · 4](https://upload.wikimedia.org/wikipedia/commons/0/0e/WUL-he16_00366_%E6%8F%85%E7%B6%93%E5%AE%A4%E9%9B%86_11.pdf#page=4) | 同 · 618 |
| 桥名 | [中间字近“于” · 6](https://zh.wikisource.org/wiki/Page:Sibu_Congkan1867-阮元-揅經室集-20-11.djvu/6) | [杜子橋 · 4](https://upload.wikimedia.org/wikipedia/commons/0/0e/WUL-he16_00366_%E6%8F%85%E7%B6%93%E5%AE%A4%E9%9B%86_11.pdf#page=4) | 杜子橋 · 618 |
| 出资者及银数 | [官士商、四千八百余两 · 7](https://zh.wikisource.org/wiki/Page:Sibu_Congkan1867-阮元-揅經室集-20-11.djvu/7) | [同 · 5](https://upload.wikimedia.org/wikipedia/commons/0/0e/WUL-he16_00366_%E6%8F%85%E7%B6%93%E5%AE%A4%E9%9B%86_11.pdf#page=5) | 同 · 619 |
| 两段掘土及水貌 | [4,794 方、4,651 方、清清泠泠 · 8](https://zh.wikisource.org/wiki/Page:Sibu_Congkan1867-阮元-揅經室集-20-11.djvu/8) | [同 · 5](https://upload.wikimedia.org/wikipedia/commons/0/0e/WUL-he16_00366_%E6%8F%85%E7%B6%93%E5%AE%A4%E9%9B%86_11.pdf#page=5) | 同 · 619 |

**供维基文库校对者复查。** [第 7 页](https://zh.wikisource.org/wiki/Page:Sibu_Congkan1867-阮元-揅經室集-20-11.djvu/7)（页版本 1059092，未校对）末栏开头录为“宫士商”。书影首字的左竖贯通下部两格，读作“官”较有据。可对照[第 9 页](https://zh.wikisource.org/wiki/Page:Sibu_Congkan1867-阮元-揅經室集-20-11.djvu/9)右起第六栏首字“官”，再对照[第 6 页](https://zh.wikisource.org/wiki/Page:Sibu_Congkan1867-阮元-揅經室集-20-11.djvu/6)右起第五栏首字“宫”的上下分离形。文选楼本和商务本此处均作“官”。建议仅核对第 7 页该字。未改动外站。

**桥名不能照此处理。** 同一卷页版本 2661332 在[不转换](https://zh.wikisource.org/zh/%E6%8F%85%E7%B6%93%E5%AE%A4%E9%9B%86_%28%E5%9B%9B%E9%83%A8%E5%8F%A2%E5%88%8A%E6%9C%AC%29/%E4%B8%89%E9%9B%86%E5%8D%B7%E7%AC%AC%E5%9B%9B)、[简体](https://zh.wikisource.org/zh-hans/%E6%8F%85%E7%B6%93%E5%AE%A4%E9%9B%86_%28%E5%9B%9B%E9%83%A8%E5%8F%A2%E5%88%8A%E6%9C%AC%29/%E4%B8%89%E9%9B%86%E5%8D%B7%E7%AC%AC%E5%9B%9B)、[繁体](https://zh.wikisource.org/zh-hant/%E6%8F%85%E7%B6%93%E5%AE%A4%E9%9B%86_%28%E5%9B%9B%E9%83%A8%E5%8F%A2%E5%88%8A%E6%9C%AC%29/%E4%B8%89%E9%9B%86%E5%8D%B7%E7%AC%AC%E5%9B%9B)界面分别显示“杜于橋”“杜于桥”“杜於橋”。[页级转录](https://zh.wikisource.org/wiki/Page:Sibu_Congkan1867-阮元-揅經室集-20-11.djvu/6)（1059091）作“杜于橋”。“於”在这里是显示转换的结果。第 6 页最右栏原图上横与下部有断隙，可比较[第 4 页](https://zh.wikisource.org/wiki/Page:Sibu_Congkan1867-阮元-揅經室集-20-11.djvu/4)“藏事于”和[第 7 页](https://zh.wikisource.org/wiki/Page:Sibu_Congkan1867-阮元-揅經室集-20-11.djvu/7)“甲子”。影印或扫描缺笔仍有可能，暂不以别本的“子”径改此页。

两段掘土先后为 4,794 方和 4,651 方，**合计 9,445 方**。文选楼本第 5 页左叶右起第四栏的“六”若被识别成“五”，合计就会少 100 方。此处沿用原单位，未推定体积、现代桥址或水道的延续性。三种印本传同一篇记文，不能当作三次独立观测。表中统一“淸”为“清”，省去标点。

## 怎样直接使用

- **查一栏。** 进入 [HTML 文件页](hangzhou-1804.html)，点右上角下载按钮，再用浏览器打开。点栏位可看数字、原图坐标和磨损提示。可选载入与馆方大图字节一致的 PNG，本机验证指纹后显示定位框。图片不会上传。无需原图也能试算、打印和导出数据。
- **复用表格。** [CSV](ledger.csv) 共 16 行数据，取 `role=entry` 得 13 笔银额和一笔钱文。`subtotal` 两行只供核对。银额整数以厘（`li`）存，1,000 厘为一两。文数用 `wen`。坐标为 2490 × 1301 图上从左上角起算的近似像素框，右、下界不含。金额栏只录数词和单位，字形按通行形式整理。
- **核对版本。** [证据表](evidence.json) 给出文件 SHA-256、页码、定位及网络显示差异。采用[四部丛刊第十一册](https://commons.wikimedia.org/wiki/File:Sibu_Congkan1867-阮元-揅經室集-20-11.djvu)、[早稻田藏文选楼本](https://commons.wikimedia.org/wiki/File:WUL-he16_00366_%E6%8F%85%E7%B6%93%E5%AE%A4%E9%9B%86_11.pdf)（1823 年序，刻印年份另考）与[1937 年商务印书馆本](https://ci.nii.ac.jp/ncid/BA85232642)（[国家图书馆阅览入口](https://taiwanebook.ncl.edu.tw/zh-tw/book/NCL-000007923/reader)，第三册印页 618–619，所检数字副本文件页 130–131）。文件指纹只标识本次核读的副本，在线阅览器的底层文件可能不同。

在本目录用 Python 3.10 或更高版本运行，无第三方依赖，默认离线。

```console
python verify.py
python -m unittest -v
```

可选参数 `--plate FILE` 核验本地碑阴 PNG。可用 `--views DIR` 核对三个卷页的原始 HTML 响应，按证据表的 zh、hans、hant 链接分别保存为 `zh.html`、`zh-hans.html` 和 `zh-hant.html`。网页修订或结构改变会触发复查。卷页版本号不能固定后来更新的嵌入页，故另记页版本和短读法。

程序检查数量、位置约束、网页与数据的一致性及故意错误样例。它不鉴定字形。银额的横向加总与原图总栏相符，也无法排除互相抵消的误读。若有异议，请指出具体栏位、印本页码或带折率的工程档案出处。

### 署名与引用

Anatole Zhou，《碑背上的二十四万文》，Project Chronicle，v1.0，2026-12-26。引用时可附本目录固定提交链接和对应栏号。

AI 承担了检索、书影和碑拓的视觉判读、整理、编程及测试。未获独立人工复核、馆方审定或文库采纳。原创文档与程序适用[作品集 MIT 许可](../../LICENSE)。只提供整理的数字、短读法和原件定位。馆藏影像、古籍、维基文库贡献者的转录及其他来源各按原有条件使用，不随本目录重新授权。
