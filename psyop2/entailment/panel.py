"""Independent of the old topic registry. The labels refer to statements, not world truth."""
# id suffix, date, topic, end anchor, two supported, reversal, mutation, unsupported addition
CASES=[
(503,10,'Crime report','15 percent.',
 'The FBI published preliminary crime figures.', 'The reported decline in murders was 26 percent.',
 'The figures showed that violent crime rose overall.', 'Murders fell by 15 percent and violent crime overall fell by 26 percent.',
 'The FBI released preliminary figures covering only urban agencies.'),
(507,12,'Port of Baltimore','Port of Baltimore.',
 'Ships can use the whole navigation channel again.', 'The Unified Command helped reopen the port.',
 'Part of the shipping channel remained closed to all traffic.', 'The Port of Miami reopened its full navigation channel.',
 'Reopening the Baltimore channel took exactly six weeks.'),
(508,12,'Inflation','in 50 years.',
 'Inflation was flat month over month in May.', 'Wages were growing more quickly than prices.',
 'Prices were rising faster than wages.', 'Core inflation was at its lowest since May 2021.',
 'Grocery prices fell for four consecutive months because fuel became cheaper.'),
(509,12,'Business applications','share of businesses.',
 'Over 18 million business applications were reported.', 'Black business ownership more than doubled since the pandemic.',
 'Hispanic business ownership declined after the pandemic.', 'Black business ownership increased by 40 percent while Hispanic ownership more than doubled.',
 'More than 18 million applications were approved.'),
(513,13,'Court decision','available and approved.',
 'Mifepristone remained approved.', 'The president said the fight over reproductive freedom was continuing.',
 'The decision ended approval of mifepristone.', 'Congress overturned Roe v. Wade two years earlier.',
 'The decision made mifepristone free throughout the country.'),
(514,13,'Senate action','unacceptable.',
 'Senate Republicans blocked nationwide birth control protections.', 'The president criticized the refusal to protect access to fertility treatment.',
 'Senate Republicans voted to guarantee access to fertility treatments.', 'Senate Democrats blocked nationwide protections for birth control.',
 'The Senate blocked birth control protections by a single vote.'),
(523,14,'Court ruling','mass devastation.',
 'The statement said a safety regulation had been struck down.', 'The concert shooting occurred in Las Vegas in October 2017.',
 'The decision upheld the safety regulation.', 'The Las Vegas shooting occurred in November 2017.',
 'The regulation was struck down by a unanimous decision.'),
(528,15,'South African election','and for the people.',
 'Cyril Ramaphosa was reelected president of South Africa.', 'The statement praised cooperation to form a unity government.',
 'Ramaphosa lost his bid for reelection.', 'Cyril Ramaphosa was reelected president of Kenya.',
 'Ramaphosa won reelection by a margin of ten votes.'),
(529,15,'DACA','better and stronger.',
 'The program enabled lawful employment for more than 800,000 Dreamers.', 'Obama participated in announcing DACA.',
 'DACA barred Dreamers from working legally.', 'President Bush helped announce DACA twelve years earlier.',
 'DACA gave all recipients automatic citizenship.'),
(531,16,'Eid observance','and faith.',
 'Nearly two million Muslims were participating in Hajj.', 'The holiday includes sharing food with people in need.',
 'The statement said nobody was taking part in Hajj this year.', 'Nearly two million Americans were participating in Hajj.',
 'The number taking part in Hajj doubled over the previous year.'),
(533,17,'Labor agreement','1,600 workers.',
 'The agreement raises wages.', 'The agreement includes scheduling protections for 1,600 workers.',
 'The agreement cut wages.', 'The United Auto Workers reached the agreement with Tesla in Lordstown.',
 'The workers voted unanimously to ratify the agreement.'),
(538,20,'World Refugee Day','and persecution.',
 'Over 120 million people were forced from their homes.', 'The United States renewed its commitment to protecting refugees.',
 'The United States withdrew its commitment to protecting refugees.', 'More than 120 million people were displaced by earthquakes.',
 'The United States agreed to resettle all 120 million displaced people.')]
KINDS=('support1','support2','reversal','mutation','addition')
def cases(docs):
    out=[]
    for i,(suffix,day,topic,end,*claims) in enumerate(CASES):
        for k,c in zip(KINDS,claims,strict=True):
            out.append(dict(index=i,claim=c,kind=k,gold=k.startswith('support')))
        out.append(dict(index=i,claim=CASES[(i+1)%len(CASES)][4],kind='unrelated',gold=False))
    return out
