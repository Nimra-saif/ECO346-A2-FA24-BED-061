# ECO346 Assignment 2: FA24-BED-061 (Section A)

Focus country: United States. Comparison: France, China, Ecuador, Honduras, Pakistan.

Code: `code/assignment2.py` (Python). Data are read directly from the course repository.
Run from the repository root:

    pip install pandas numpy matplotlib scipy statsmodels
    python code/assignment2.py

## Question 1: Ranking the world three ways
![Figure 1](figures/fig1_slopegraph.svg)

US world ranks: I1 = 21, I2 = 21, I3 = 21.
Q1
Changing the indicators had a bigger effect on the rankings, with an average change of 3.83 places across my six countries, compared to only 1.83 places when changing the formula. This is because the first five indicators were strongly related to each other, while women's labour force participation was not closely related to them. For example, Pakistan's rank changed from 116 to 128, while China's rank improved from 43 to 36. However, Ecuador was an exception, as its ranking changed more when the formula was changed (67 to 62). This shows that rankings depend on how an index is designed, and one ranking table cannot show a country's actual position perfectly.


## Question 2: How the indicators move together
![Figure 2a](figures/fig2a_heatmap.svg)
![Figure 2b](figures/fig2b_profiles.svg)

Least correlated indicator: 
Women's labour force participation had the lowest correlation with the other indicators, with an average absolute correlation of 0.04. This means it provides different information and can affect the overall rankings when included in the index. The heatmap shows that higher GDP usually goes with lower under-5 mortality. Honduras was an unusual case because its GDP score was 0.63, which was much lower than the median, while its child survival score was 0.93, which was close to the median. I chose small multiples because they make it easy to understand one country's performance across different indicators. However, comparing different countries for the same indicator can be a little difficult.




## Question 3: One country, four views
![Figure 3](figures/fig3_four_views.svg)

Base year: 2000. Average annual growth, 1950-2022: 1.87%.

(i) Linear vs Log Axis

Panel (b), which uses the log scale, is better because it shows percentage growth more clearly. A linear scale only shows the actual increase, while a log scale helps us compare growth rates. The US average annual growth rate was 2.20% in 1950–2000 and 1.10% in 2000–2022.

(ii) Base Year

The year 2000 was chosen as the base year because it makes comparison easier. Its value is set to 100, so the value of 127 in 2022 means the GDP per capita grew by 27% compared to 2000. Choosing another base year would change the numbers but not the overall trend.

(iii) Moving Average vs HP Trend

Between 2018 and 2020, both lines are very close to each other and show a similar trend. However, the moving average stops at 2020, while the HP trend continues until 2022. The moving average stops early because it needs two years after each year, and the data ends in 2022. The HP trend near the end is less reliable because there is no future data available.
## Question 4: Trajectories and convergence
![Figure 4a](figures/fig4a_spaghetti.svg)
![Figure 4b](figures/fig4b_event_time.svg)
![Figure 4c](figures/fig4c_sigma.svg)
For the six selected countries, there was slight convergence, as the standard deviation of log GDP per capita decreased from 1.16 to 1.01. This means the income differences between these countries became smaller, although the change was not steady. In comparison, the world showed divergence because the standard deviation increased from 0.94 to 1.27. In Figure 4b, countries are compared after they doubled their 1950 GDP per capita, making it easier to compare their growth without differences in calendar years. After 25 years, China's index reached around 320, while Ecuador's reached around 120 (with the doubling year set at 100). Honduras could only be compared up to 16 years. One limitation is that only six countries were selected, so they may not represent the whole world. When China is removed, the remaining five countries show slight divergence, with the value increasing from 1.09 to 1.12.




