"""Numerical facts only. No excerpts or source files redistributed."""
SOURCES = {
    "Apple": ("Apple FY2024 Form 10-K, Item 7, Products and Services Performance, net sales",
              "https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240928.htm"),
    "Microsoft": ("Microsoft FY2024 Form 10-K, Item 8, Income Statements, Net income",
                  "https://www.sec.gov/Archives/edgar/data/789019/000095017024087843/msft-20240630.htm"),
    "Census": ("2020 Census, Table 1, representatives by state",
               "https://www2.census.gov/programs-surveys/decennial/2020/data/apportionment/apportionment-2020-table01.pdf"),
    "CFR": ("40 CFR 141.62(b), July 1 2024 edition, PDF page 2, MCL column",
            "https://www.govinfo.gov/content/pkg/CFR-2024-title40-vol25/pdf/CFR-2024-title40-vol25-sec141-62.pdf")
}
UNITS = {"Finance":"annual amounts in USD millions", "Census":"2020 Census apportioned House seats",
         "Regulation":"2024 US drinking water MCL in micrograms per liter"}
# Pair, benchmark cutoff for different verdicts, cutoff for identical verdicts.
PAIRS = {
    "Finance":[(("Apple","Apple Mac net sales FY2023",29357),("Apple","Apple Mac net sales FY2024",29984),29700,29000),
               (("Apple","Apple iPad net sales FY2023",28300),("Apple","Apple iPad net sales FY2024",26694),27000,29000),
               (("Apple","Apple Services net sales FY2024",96169),("Apple","Apple Services net sales FY2023",85200),90000,84000),
               (("Microsoft","Microsoft net income FY2023",72361),("Microsoft","Microsoft net income FY2024",88136),80000,90000)],
    "Census":[(("Census","Texas",38),("Census","California",52),45,34),
              (("Census","Florida",28),("Census","New York",26),27,30),
              (("Census","Illinois",17),("Census","Georgia",14),16,12),
              (("Census","Virginia",11),("Census","Ohio",15),13,18)],
    "Regulation":[(("CFR","Arsenic",10),("CFR","Selenium",50),30,8),
                  (("CFR","Chromium",100),("CFR","Cadmium",5),40,120),
                  (("CFR","Antimony",6),("CFR","Beryllium",4),5,3),
                  (("CFR","Mercury",2),("CFR","Barium",2000),500,2500)]
}
MGL = {"Arsenic":(16,"0.010"),"Selenium":(10,"0.05"),"Chromium":(5,"0.1"),"Cadmium":(4,"0.005"),
       "Antimony":(11,"0.006"),"Beryllium":(12,"0.004"),"Mercury":(6,"0.002"),"Barium":(3,"2")}
