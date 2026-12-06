from pathlib import Path
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT=Path(r'C:\Users\ado19\Documents\Codex\2026-10-11\rea')
SRC=ROOT/'outputs'/'multimodal_stock_prediction_proposal_expanded.docx'
OUT=ROOT/'outputs'/'multimodal_stock_prediction_proposal_plain_language.docx'
doc=Document(SRC)
p=doc.paragraphs

replacements={
0:'Predicting Short Term Stock Changes Using News and Price Data',
2:'Abstract',
3:'This project asks a simple question: can news stories help a machine learning system make better short-term stock predictions than past price data alone? We will study 30–50 companies from several business areas. At the end of each trading day, the system will use prices and news available at that time to predict how each stock will change over the next five trading days compared with the S&P 500, a broad measure of large U.S. companies. One model will learn from price and trading data. A second model will learn from news. We will test three ways to combine their predictions. We will train on older data, choose settings using a later period, and evaluate the final system on dates it has never seen. The main results will show how well the models predict and rank stocks. A simple historical buying test will show whether the rankings remain useful after estimated trading costs. We will share the code, evaluation method, and a small dashboard for exploring the results.',
4:'Specific Aims',
5:'Train a model on past prices and trading activity. Compare a simple rule, XGBoost, and an LSTM model that learns patterns across days.',
6:'Train a separate model to read company and industry news and predict the same five-day outcome.',
7:'Test three ways to combine the price and news predictions: a fixed average, a small neural network, and a model that changes the balance for each prediction.',
8:'Compare every approach on later dates that were not used for training. Report both successes and failures, and explain when news helps.',
9:'Background and Rationale',
10:'Past prices show how a stock has moved and how actively it has been traded. News tells us about events that those numbers may not describe yet, such as an earnings announcement or a new rule affecting an industry. Neither source can reliably tell us the future by itself. We want to find out whether using them together improves short-term predictions.',
11:'Research Design and Method',
12:'What the system predicts',
13:'The system makes one prediction for each company at the end of a trading day. It uses about 30 earlier trading days of price data, along with news published before that day’s market close. We will never give the model information that appeared after the prediction was made.',
15:'Figure 1. The price and news models make separate predictions. We test three ways to combine them, then compare the rankings.',
16:'Preparing the data',
17:'Choose 30–50 companies from several business areas. Choose them using data from the training period, record changes in their stock symbols, and explain any missing companies or dates.',
18:'Check when each news story was published. Remove duplicate stories and connect each story to the companies or business areas it discusses. Review unclear matches by hand.',
19:'Build price inputs from days that have already ended. Include price changes, trading activity, recent trends, and how much prices have moved up and down. Calculate any scaling values from training data only.',
20:'Choose one fixed window of recent news and a maximum number of stories for each prediction. Record when no relevant story exists; “no news” is different from neutral news.',
21:'Check missing days, stock splits, dividends, and matching benchmark dates before calculating the answer each model will learn to predict. If the needed opening and closing prices are unavailable, choose one new rule before looking at test results and use it for every model.',
22:'Model for past prices',
23:'The main price model will be a small LSTM. An LSTM is a neural network designed to learn from an ordered sequence, so it can read roughly 30 trading days in order and make one prediction. We will keep it small, stop training when validation results stop improving, and use settings chosen before the final test. XGBoost will provide a strong comparison using summaries of the same price history. We will also test a prediction of no difference from the S&P 500 and a simple recent-trend rule. These simpler approaches matter: a more complex model is useful only if it performs better on new data.',
24:'Model for news',
25:'The news model will start with FinBERT [4], [10], an existing model trained to represent financial writing. We will use it to turn headlines and available article text into numbers the system can learn from. A small part of our model will decide how much attention to give each relevant story, combine the stories, and predict the five-day difference from the S&P 500. It will also use how many stories appeared, whether they discuss one company or a wider business area, and their positive or negative tone. The same industry news may matter differently for different companies. We will compare this full approach with a simpler model that uses only average news tone.',
26:'Financial PhraseBank [5], [9] contains short financial sentences labeled as positive, negative, or neutral. We may use it to train the part of our model that recognizes tone. We will not claim to have independently tested a model on PhraseBank if that model already learned from those sentences; this includes a commonly used FinBERT version [11]. To predict stock changes, the news model will learn from news and later prices in FNSPID. We will first train only the smaller parts we add to FinBERT. If the validation results support it, we will also update a few of FinBERT’s upper layers. If full article text is too scarce, we will use headlines and report that choice.',
27:'Combining the two models',
28:'The price model and news model will each predict the same company’s outcome for the same date. First, we will try one fixed average of their predictions, with the balance chosen using validation data. Second, a small neural network will learn how to combine them. Third, a “gate” will choose a different balance for each case. For example, it can consider how many relevant stories appeared, whether those stories agree, how much prices have recently moved, and whether the two models disagree. When there is no useful news, the gate will favor the price model. We will check what the gate actually learns; we will not assume it behaves this way simply because it was designed to.',
29:'Training plan',
30:'We will first create a saved record for each company and date, including exactly which prices and stories were available then. We will train the two models separately and test each one on its own. To train the combined models fairly, we will ask the price and news models to predict dates that were not included in their own training data. We will repeat this across several earlier-to-later training windows, always leaving a five-day gap when a training answer could overlap a prediction period. The combined models will learn from those realistic predictions. A later validation period will be used to choose model settings. After all choices are fixed, we will run the final test once. We will save the data version, model settings, random seeds, and excluded records so the experiment can be repeated.',
31:'Data Sources and Experiments',
32:'Data sources',
33:'Before training, we will check how much usable data each source contains for the companies and years we need. Table 1 gives a direct link to each source and explains its role. FNSPID and Financial PhraseBank are the main sources. The others are possible additions. The project does not assume a paid data subscription. Alpha Vantage currently lists the full adjusted daily price service as premium [12], so we will use it only if the needed data are available to us under permitted access.',
35:'Table 1. Click a source name to open it. We will record any limits on access, reuse of article text, or completeness of price data.',
36:'Building examples and dividing the data',
37:'We plan to study 30–50 companies from technology, banking and other financial services, health care, energy, manufacturing, consumer businesses, and communications. We will record why each company was chosen before checking the final test period. For every company and date, the saved example will include the price history, the news that was available by the cutoff, the model inputs, and what happened over the following five trading days. We will keep enough source information to check how each example was built.',
38:'Our first choice is to train on 2017–2020, choose model settings on 2021, and use 2022–2023 only for the final test. We will change these years only if the early data check shows that the sources do not cover them well enough. Every company will use the same date boundaries. We will leave a gap near each boundary so a five-day answer from one period does not reach into the next. The models will be compared on the same company-date examples. We will decide all model settings and historical buying rules before opening the final test results.',
39:'Models and focused comparisons',
40:'Price models: a prediction of no difference from the S&P 500, a recent-trend rule, XGBoost, and the LSTM. News models: average news tone and the full FinBERT-based model.',
41:'Combined models: a fixed average, a small neural network, and the changing-weight gate. All three use predictions from the same two base models.',
42:'News checks: remove one news feature at a time to see whether it matters. Compare company-only stories with company and industry stories. Also test different limits on the number of stories read.',
43:'Other checks: report results separately by business area, amount of news coverage, recent price movement, and different parts of the historical record.',
44:'Testing and Validation',
45:'How we measure prediction quality',
46:'Our main measure asks whether the model puts the companies in the right order each day. We will compare its predicted ranking with the ranking based on what actually happened over the next five trading days. We will use Spearman rank correlation for this comparison; a higher value means the predicted order is closer to the actual order. We will also report the average size of prediction errors, whether the model correctly predicts which stocks beat the S&P 500, and how many companies and dates were included. Every model will be measured on the same examples. Results will be shown for both the validation period and the separate final test period.',
47:'Nearby dates share some of the same five-day outcome, so their errors are not independent. To show how uncertain a measured improvement is, we will repeatedly resample groups of nearby dates, keeping all companies from each date together. We will report the difference between each combined model and the better of the two separate models, as well as the difference between the changing-weight gate and the fixed average. We will compare each model with the simple “no difference” rule too. This makes it easier to see whether a small numerical gain is meaningful or could reflect the particular test period.',
48:'Simple historical buying test',
49:'Once a week, we will use each model’s ranking to select the five stocks it places highest. The test will buy equal amounts at the next market opening and sell them at the end of the fifth trading day. We will compare this with following the S&P 500 and with buying equal amounts of every company in our study. We will report total growth, average yearly growth, how uneven the results were, the largest fall after a peak, how often the holdings changed, and how results change after estimated trading costs. This is only a historical check of the rankings; it does not show what will happen in future trading.',
50:'The test will only buy stocks. It will not borrow money or bet on falling prices. We will use the same day of the week for every model, and a new set of stocks will be chosen only after the previous five-day period ends. Costs will be counted when stocks are bought and sold. We will show results with no costs and with two realistic cost assumptions. The comparison with the S&P 500 will use the same dates. We will also write down, before the test, what happens if a chosen stock has no usable opening price or stops trading.',
51:'Checks and error analysis',
52:'Check that every price and news story used for a prediction was available before that prediction was made. Check that five-day outcomes do not cross the boundaries between training, validation, and test periods.',
53:'Check that data cleaning and scaling learned only from the training period. Also check that duplicate news stories do not enter the data twice and that the combined models learn from predictions made on previously unseen dates.',
54:'Compare each combined model with the better separate model and the simple rules on exactly the same dates. Show both the size of a change and the uncertainty around it.',
55:'Study errors after major news, on days with little news, across business areas, and during years with different market conditions. Report where missing data or the chosen companies may limit the conclusion.',
56:'We will trace a sample of final predictions back to the exact prices and stories used to make them. Another check will confirm that a repeated story or an incorrectly dated story cannot give the model advance knowledge of a later event. We will save each model’s predictions and the actual outcomes so every reported result can be calculated again. If an important data problem remains, we will describe how it might change the result.',
57:'A small Streamlit dashboard will show prices, news, the separate model predictions, the combined prediction, and the final ranking for selected dates. It will use the same saved results as the research tables. A story that receives more attention from the model will be shown as a model observation, not proof that the story caused a price change.',
58:'Final deliverables',
59:'The final package will contain the code, the rules used to choose companies, a list of data fields, the training and test dates, model settings, saved predictions, and the calculations behind the reported results. We will share article text only if its source allows reuse; otherwise we will provide article identifiers and instructions for obtaining it. The paper will include overall results and clear examples of mistakes. It will distinguish better rankings from better results after trading costs. If news or the changing-weight model does not help, that finding will still be reported, along with possible reasons such as limited coverage or changing market conditions. Any change to the company list, prediction rule, or test years made after the first data check will be recorded before final testing.',
61:'Timeline and Milestones',
63:'If time or data are limited, we will simplify the dashboard and skip the optional GDELT and SEC work first. The essential project is a clean dataset, a price model, a news model, at least one trained way to combine them, and a fair comparison on later dates.',
64:'Key References',
}

for index,text in replacements.items():
    p[index].text=text
p[15].alignment=WD_ALIGN_PARAGRAPH.LEFT

# Give the prediction task a concrete three-step explanation.
picture_para=p[14]
picture_para.insert_paragraph_before('We then measure the stock’s percentage price change from the next day’s opening to the close five trading days later. We subtract the S&P 500’s percentage change over those same times. For example, if a stock rises 3% and the S&P 500 rises 1%, the outcome is +2 percentage points. We will correct prices for stock splits and dividends so those events do not create false changes.')
picture_para.insert_paragraph_before('For each company, the system gives one predicted difference in percentage points. We sort those numbers to rank the companies. Any buy, sell, or hold label shown in the dashboard will come from fixed rules applied to this prediction; it is not a separate model.')

# Split the rationale into two short paragraphs.
p[11].insert_paragraph_before('Earlier studies have shown that models can combine text and prices [6], and FNSPID provides data for this kind of work [7]. Our project will compare the two sources under one clear set of rules. We will test whether news adds useful information beyond prices and whether a model that changes how much it trusts news performs better than a simple average. An LSTM is used to study sequences of prices [1], XGBoost gives us a strong comparison [2], and FinBERT gives us a starting point for reading financial news [3], [4].')

table1=doc.tables[0]
uses=[
    'Past news stories and stock prices. We will select the companies and years we need, then check dates, missing text, and price quality.',
    'Short sentences labeled positive, neutral, or negative. We may use these to train and compare the news-tone part of the model.',
    'A possible source of extra daily prices or a cross-check, but only if the needed history is available under permitted access.',
    'A possible source of recent news links and publication details for the dashboard. It will not be our main historical text source.',
    'A possible source of company filing dates for future work. It is not needed for the first version of the model.'
]
for i,use in enumerate(uses,1): table1.cell(i,1).text=use
table2=doc.tables[1]
milestones=[
    ('Check data and settle the plan','Confirmed companies, data coverage, prediction rule, and date splits'),
    ('Build the dataset','Clean company-by-date examples and checks against using future information'),
    ('Train separate models','Simple comparisons, price model, news model, and validation results'),
    ('Test model combinations','Fixed average, small neural network, changing-weight model, and news checks'),
    ('Run final evaluation','Results on untouched dates, uncertainty estimates, and historical buying test'),
    ('Complete course deliverables','Research paper, reproducible code, and dashboard demonstration')
]
for i,(work,evidence) in enumerate(milestones,1):
    table2.cell(i,1).text=work; table2.cell(i,2).text=evidence
for row in table2.rows:
    for cell in row.cells:
        for paragraph in cell.paragraphs:
            paragraph.paragraph_format.line_spacing=1.0
            paragraph.paragraph_format.space_after=Pt(0)
            for run in paragraph.runs: run.font.size=Pt(9.1)

# Replace the embedded figure with a simpler version at the same physical size.
im=Image.new('RGB',(2000,840),'white'); d=ImageDraw.Draw(im)
regular=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',34)
bold=ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf',34)
small=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',30)
def box(x0,y0,x1,y1,lines,fill='#F2F4F6',font=regular):
    d.rounded_rectangle((x0,y0,x1,y1),radius=18,fill=fill,outline='#303840',width=3)
    h=45; top=(y0+y1-len(lines)*h)//2
    for j,line in enumerate(lines):
        w=d.textbbox((0,0),line,font=font)[2]
        d.text(((x0+x1-w)//2,top+j*h),line,font=font,fill='#111111')
def arrow(x0,y0,x1,y1):
    import math
    d.line((x0,y0,x1,y1),fill='#303840',width=5)
    a=math.atan2(y1-y0,x1-x0)
    pts=[(x1-19*math.cos(a-.5),y1-19*math.sin(a-.5)),(x1-19*math.cos(a+.5),y1-19*math.sin(a+.5)),(x1,y1)]
    d.polygon(pts,fill='#303840')
box(50,35,900,150,['Past prices and trading activity'],font=bold)
box(1100,35,1950,150,['News with publication dates'],font=bold)
arrow(475,150,475,200); arrow(1525,150,1525,200)
box(50,205,900,340,['Numbers from the past 30 days'],font=regular)
box(1100,205,1950,340,['Find the companies in each story'],font=regular)
arrow(475,340,475,395); arrow(1525,340,1525,395)
box(50,400,900,535,['LSTM model','Prediction from prices'],fill='#E8EEF4',font=regular)
box(1100,400,1950,535,['FinBERT and news model','Prediction from stories'],fill='#E8EEF4',font=regular)
arrow(475,535,800,610); arrow(1525,535,1200,610)
box(570,610,1430,710,['Try three ways to combine predictions'],fill='#DFE9F2',font=bold)
arrow(1000,710,1000,745)
box(360,750,1640,830,['Predict  →  rank companies  →  test results'],font=small)
buf=BytesIO(); im.save(buf,format='PNG',dpi=(300,300))
shape=doc.inline_shapes[0]
rid=shape._inline.graphic.graphicData.pic.blipFill.blip.embed
doc.part.related_parts[rid]._blob=buf.getvalue()

# Slightly more open body text while staying within the six-page limit.
doc.styles['Normal'].font.size=Pt(10.8)
doc.styles['Normal'].paragraph_format.line_spacing=1.15
doc.styles['Normal'].paragraph_format.space_after=Pt(5.5)
doc.styles['Small Academic'].font.size=Pt(9.0)
doc.styles['Small Academic'].paragraph_format.space_after=Pt(2.5)
doc.core_properties.title='Predicting Short Term Stock Changes Using News and Price Data'
doc.save(OUT)
print(OUT)
