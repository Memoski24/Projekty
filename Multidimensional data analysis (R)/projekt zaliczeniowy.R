library (tidyverse)
library (car)
library(openxlsx)
library(dplyr)
library(ggplot2)
library(rstatix)
library(tidyr)
library(lm.beta)

baza <- read.xlsx("liderzy_clear.xlsx")

Uwes_all <- baza%>%
  select(73:81)
#utworzenie bazy Uwes_all

Uwes_all <- Uwes_all%>%  
  mutate(across(1:9,~ case_match(.,
                                 "Never" ~ 0,
                                 "A few times a year or less" ~ 1,
                                 "Once a month or less" ~ 2,
                                 "A few times a month" ~ 3,
                                 "Once a week" ~ 4,
                                 "A few times a week" ~ 5,
                                 "Always" ~ 6,
                                 .default = NA_real_
  )))
#zmiana danych jakościowych na liczbowe w celu łatwiejszej analizy 

Uwes_all <- Uwes_all %>%
  mutate(UWES_vigor = rowMeans(select(.,UWES1,UWES2,UWES5)))

Uwes_all <- Uwes_all %>%
  mutate(UWES_dedication = rowMeans(select(.,UWES3,UWES4,UWES7)))

Uwes_all <- Uwes_all %>%
  mutate(UWES_absorption = rowMeans(select(., UWES6,UWES8,UWES9)))
#zgrupowanie i wyliczenie średniej z trzech kategorii UWES

Uwes_all <- Uwes_all %>%
  mutate(UWES_mean = rowMeans(select(., num_range("UWES", 1:9)), na.rm = TRUE))
#wyliczenie wartości zaangażowania UWES

summary(Uwes_all$UWES_mean)
#podsumowanie danych 

sd(Uwes_all$UWES_mean)
# sprawdzenie średniego odchylenia

shapiro.test(Uwes_all$UWES_mean)
# sprawdzenie rozkładu



summary(Uwes_all$UWES_vigor) 
summary(Uwes_all$UWES_dedication)
summary(Uwes_all$UWES_absorption)
#podsumowania zliczonych tabel w celu porównania średnie energi wśród podskal

ggplot(Uwes_all, aes(x = UWES_mean)) +
  geom_histogram(
    bins = 20,
    fill = "#E75480",   
    color = "black",
    alpha = 0.85
  ) +
  geom_vline(
    xintercept = mean(Uwes_all$UWES_mean, na.rm = TRUE),
    linetype = "dashed",
    linewidth = 1
  ) +
  labs(
    title = "Rozkład zaangażowania (UWES)",
    subtitle = paste0(
      "M = ", round(mean(Uwes_all$UWES_mean, na.rm = TRUE), 2),
      " | SD = ", round(sd(Uwes_all$UWES_mean, na.rm = TRUE), 2)
    ),
    x = "Średnie zaangażowanie (UWES)",
    y = "Liczba obserwacji"
  ) +
  theme_minimal() +
  theme(
    plot.title = element_text(face = "bold"),
    plot.subtitle = element_text(size = 10),
    axis.title = element_text(size = 11)
  ) +
  xlim(0, 6)
#Sprawdzenie rozkładu zaangażowania(UWES) na wykresie

gses_all <- baza %>% 
  select(., starts_with("GSE"))
# tworzenie tabeli gses

gses_all <- gses_all %>% 
  mutate(across(1:6, ~case_match(.,
                                 "Wcale nieprawdziwe" ~ 1,
                                 "Raczej nieprawdziwe" ~ 2,
                                 "Raczej prawdziwe" ~ 3,
                                 "Całkowicie prawdziwe" ~ 4,
                                 .default = NA_real_
                                 
  )))

gses_all <- gses_all %>%
  mutate(gses_mean = rowMeans(select(., starts_with("GSE"))))
#Zmiana danych na liczbowe

GSES_UWES <- data.frame(
  GSES = gses_all$gses_mean,
  UWES = Uwes_all$UWES_mean
)

GSES_UWES <- GSES_UWES%>%
  na.omit()
#utworzenie tabeli potrzebnej do późniejszych histogramów

gses_all <- gses_all %>%
  mutate(sum_gses = rowSums(.))

gses_industry <- data.frame(
  gses = gses_all$sum_gses,
  industry = baza$industry
)

gses_industry <- gses_industry%>%
  na.omit()
#Utworzenie tabeli potrzebnej do niektórych testów

RankGW <- data.frame(
  gses_mean = gses_all$gses_mean,
  UWES_mean = Uwes_all$UWES_mean
)
RankGW <- RankGW%>%
  na.omit
#Stworzenie tabeli potrzebnej do późniejszego badania korelacji

gses_all <- gses_all %>%
  filter(complete.cases(.))
#przefiltrowanie wyników(Usunięcie NA)

View(gses_all)
# tworzymy kolumnę gses_sum pokazująca sumę uzyskaną na skali gses
# skala gses - skala badająca poczucie sprawczości
# uzyskana suma zawiera się w przedziale 6 - 24

Liders_all <- baza%>% 
  select(.,starts_with("z"))
#utworzenie bazy Liders_all

Liders_all <- Liders_all %>% 
  mutate(across(.fns = ~case_when(
    . == "To nie jest dla mnie ważne" ~ "Unimportant to me",
    . == "Trochę ważne" ~ "Somewhat important",
    . == "Ważne (ale nie najważniejsze)" ~ "Important (but not the most)",
    . == "Jest to dla mnie bardzo ważne" ~ "It is very important to me",
    TRUE ~ as.character(.)
  )))
#ujednolicenie zmiennych w celu
Liders_all <- Liders_all%>%
  select(-z3.att.check)%>%
  mutate(across(1:32, ~case_match(.,
                                  "Unimportant to me" ~ 0,
                                  "Somewhat important" ~ 1,
                                  "Important (but not the most)" ~ 2,
                                  "It is very important to me" ~ 3,
                                  .default = NA_real_
                                  
  )))
#zmiana danych jakościowych na liczbowe oraz usunięcie tabeli z3.att.check
#,która była jedynie sprawdzeniem uwagi kwestionowanych

Liders_all<- Liders_all %>%
  mutate(Liders_z1 = rowMeans(across(starts_with("z1"))))%>%
  mutate(Liders_z2 = rowMeans(across(starts_with("z2"))))%>%
  mutate(Liders_z3 = rowMeans(across(starts_with("z3"))))
#wyliczenie średniej z każdego “gatunku” pytań

Liders_all <- Liders_all %>% 
  mutate(Liders_mean = rowMeans(across(starts_with("Liders"))))
#Średnia z każdego “gatunku” pytań 

#Zaangażowanie a branże
table(baza$industry) #sprawdzamy liczbę osób w każdej branży
prop.table(table(baza$industry)) * 100 #zamieniamy na procenty

df_industry_uwes <- baza %>%          
  summarise(
    industry = baza$industry,
    uwes = Uwes_all$UWES_mean
  ) 

df_industry_uwes_bez_nd <- df_industry_uwes%>%
  filter(industry != "Nie dotyczy")
#odfiltrowujemy osoby, których branża to “Nie dotyczy”, aby nie zniekształcić reszty wyników

srednie_branz <- df_industry_uwes_bez_nd %>% 
  filter(!is.na(industry), !is.na(uwes)) %>%
  group_by(industry) %>%
  summarise(
    liczba_osob = n(),
    srednie_zaangazowanie = mean(uwes),
    odchylenie_standardowe = sd(uwes),
    minimum = min(uwes),
    maksimum = max(uwes)
  ) %>%
  arrange(desc(srednie_zaangazowanie))
#tabela średniego zaangażowania zależnie od branży

print(srednie_branz)

srednie <- df_industry_uwes_bez_nd %>%
  filter(!is.na(industry), !is.na(uwes)) %>%
  group_by(industry) %>%
  summarise(
    srednia = mean(uwes),
    sd = sd(uwes),
    n = n()
  ) %>%
  mutate(industry = reorder(industry, -srednia))
#dodatkowo obliczamy dane do wykresu

df_industry_gses <- data.frame(
  industry = gses_industry$industry,
  gses = gses_industry$gses
)
#Zestawiamy dane do wykresu ogólnego branż i poczucie skutecznosci (ale nieistotne statystycznie)

ggplot(srednie, aes(x = industry, y = srednia, fill = industry)) +
  geom_col(width = 0.7) +
  geom_errorbar(aes(ymin = srednia - sd, ymax = srednia + sd), 
                width = 0.2, color = "black") +
  geom_text(aes(label = paste0(round(srednia, 2), "\n(n=", n, ")")), 
            vjust = -0.5, size = 3) +
  labs(title = "Średnie zaangażowanie a branże",
       x = "Branża",
       y = "Średnie zaangażowanie (UWES)") +
  theme_minimal() +
  theme(axis.text.x = element_text(angle = 45, hjust = 1),
        legend.position = "none") +
  ylim(0, 6) +
  scale_fill_viridis_d(option = "plasma")
#Wykres średniego zaangażowania względem branży

#Poczucie skuteczności i branże

shapiro.test(df_industry_uwes_bez_nd$uwes) 
#sprawdzamy czy dane są normalne 

kruskal.test(gses ~ industry, data = df_industry_gses) 
#Test kruskala - sprawdzamy czy branże różnią się poczuciem skuteczności

kruskal.test(uwes ~ industry, data = df_industry_uwes_bez_nd) 

dunn_test(uwes ~ industry, data = df_industry_uwes_bez_nd, p.adjust.method = "bonferroni")
dunn_holm <- dunn_test(uwes ~ industry, data = df_industry_uwes_bez_nd, 
                       p.adjust.method = "holm")
print(dunn_holm)
dunn_bh <- dunn_test(uwes ~ industry, data = df_industry_uwes_bez_nd,
                     p.adjust.method = "BH")
print(dunn_bh)
#Testy aby sprawdzić istotne różnice pomiędzy parami

wilcox_wynik <- wilcox.test(
  df_industry_uwes_bez_nd$uwes[df_industry_uwes_bez_nd$industry == "gastronomy"],
  df_industry_uwes_bez_nd$uwes[df_industry_uwes_bez_nd$industry == "recruitment"]
)
#Wykonujemy test Wilcoxona dla 2 skrajnych grup: gastronomy vs recruitment, aby #sprawdzić czy tutaj będzie różnica istotna statystycznie

print(wilcox_wynik)
#Pomimo że testy post-hoc Dunna nie wykazały istotnych różnic, porównanie skrajnych
#branż Wilcoxonem ujawniło,
#że pracownicy w branży rekrutacyjnej wykazują istotnie wyższe zaangażowanie, niż #pracownicy gastronomii

statystyki_detal <- df_industry_uwes_bez_nd %>%
  filter(industry %in% c("gastronomy", "recruitment")) %>%
  group_by(industry) %>%
  summarise(
    n = n(),
    srednia = round(mean(uwes), 3),
    mediana = round(median(uwes), 3),
    sd = round(sd(uwes), 3),
    q1 = round(quantile(uwes, 0.25), 3),
    q3 = round(quantile(uwes, 0.75), 3)
  )

print(statystyki_detal)
#Statystyki pomiedzy skrajnymi branżami


ggplot(statystyki_detal, aes(x = industry, y = srednia, fill = industry)) +
  geom_col(width = 0.6) +
  geom_errorbar(aes(ymin = q1, ymax = q3), width = 0.2, size = 1) +
  geom_text(aes(label = paste0("M=", srednia, "\nn=", n, 
                               "\nSD=", sd)), 
            vjust = -0.5, size = 3.5) +
  labs(title = "Porównanie Gastronomy vs Recruitment",
       x = "Branża",
       y = "Średnie zaangażowanie (UWES)") +
  theme_minimal() +
  scale_fill_manual(values = c("yellow", "darkblue")) +
  ylim(0, 6)
#Wykres porównujący te branże

ggplot(df_industry_gses, aes(x = industry, y = gses)) +
  geom_boxplot(fill = "purple") +
  labs(title = "Poczucie skuteczności (GSES) a branże",
       x = "Branża", y = "GSES (6-24)")+
  theme(axis.text.x = element_text(angle = 45, hjust = 1))

ggplot(Uwes_all, aes(x = UWES_mean)) +
  geom_histogram(bins = 20, fill = "lightblue", color = "black", alpha = 0.8) +
  geom_vline(aes(xintercept = mean(UWES_mean, na.rm = TRUE)), 
             color = "red", linetype = "dashed", size = 1) +
  geom_vline(aes(xintercept = median(UWES_mean, na.rm = TRUE)), 
             color = "darkgreen", linetype = "dotted", size = 1) +
  annotate("text", x = mean(Uwes_all$UWES_mean, na.rm = TRUE), y = 50,
           label = paste0("Średnia = ", round(mean(Uwes_all$UWES_mean, na.rm = TRUE), 2)),
           color = "red", hjust = -0.1) +
  annotate("text", x = median(Uwes_all$UWES_mean, na.rm = TRUE), y = 45,
           label = paste0("Mediana = ", round(median(Uwes_all$UWES_mean, na.rm = TRUE), 2)),
           color = "darkgreen", hjust = 1.1) +
  labs(title = "Rozkład średniego zaangażowania",
       subtitle = paste("n =", sum(!is.na(Uwes_all$UWES_mean)), 
                        "osób"),
       x = "Średni wynik UWES",
       y = "Liczba osób") +
  theme_minimal() +
  theme(plot.title = element_text(face = "bold", size = 14),
        plot.subtitle = element_text(color = "gray40", size = 10))
# Wykres wszystkich branż i poczucia skuteczności
#z jakiegoś powodu wykres czasem się nie ładuje za pierwszym razem, ale wywołanie go ponownie powinno rozwiązać problem

summary(gses_all$gses_mean) 

summary(Liders_all$Liders_mean)

# wyliczamy korelację między gses i uwesem. Będziemy korzystać z metody spearmana, #ponieważ jest ona bardziej adekwatna do metod wykorzystujących zmienne porządkowe

hist(gses_all$sum_gses, 
     col = "lightblue",
     main = "Poczucie skuteczności",
     xlab = "GSES (6-24)",
     ylab = "Liczba osób")

shapiro.test(gses_all$gses_mean)

hist(Uwes_all$UWES_mean,
     col = "lightgreen",
     main = "Rozkład średniego zaangażowania",
     xlab = "Średni UWES (0-6)",
     ylab = "Liczba osób",
     breaks = 15)
#sprawdzenie rozkładu średniego zaangażowania

shapiro.test(Uwes_all$UWES_mean)


plot(rank(RankGW$gses_mean), rank(RankGW$UWES_mean))
# sprawdzanie rang, a nie stricte zależności
plot(RankGW$gses_mean, RankGW$UWES_mean)
# na podstawie analizy wykresów wychodzi, że nie ma korelacji między średnim #zaangażowaniem a średnim poczuciem sprawczości

cor(RankGW$gses_mean, RankGW$UWES_mean, use = "complete.obs")
cor(RankGW$gses_mean, RankGW$UWES_mean, use = "complete.obs", method = "spearman")
# dla pewności wyliczyłam korelację liczbowo

# robimy tabelę krzyżową między zaangażowaniem a poczuciem skuteczności
gses_cat <- cut(
  RankGW$gses_mean,
  breaks = quantile(gses_all$gses_mean, probs = 0:3/3, na.rm = TRUE),
  include.lowest = TRUE,
  labels = c("Niska", "Średnia", "Wysoka")
)

uwes_cat <- cut(
  RankGW$UWES_mean,
  breaks = quantile(Uwes_all$UWES_mean, probs = 0:3/3, na.rm = TRUE),
  include.lowest = TRUE,
  labels = c("Niskie", "Średnie", "Wysokie")
)


tab <- table(gses_cat, uwes_cat)
tab


mosaicplot(
  tab,
  color =  c("#F2B5D4","#E75480", "#C2185B"),
  main = "UWES a GSES",
  xlab = "Poziom poczucia skuteczności (GSES)",
  ylab = "Poziom zaangażowania w pracę (UWES)",
  border = "white",
  cex.axis = 0.9,
  cex.main = 1.1
)
# tworzenie tabeli i wykresu pokazującego, jak wiele jest elementów w danej grupie 
# na tym wykresie pokazuje się natężenie osób w danej grupie - im większe natężenie, tym liczniejsza grupa
# w ten obrazowy sposób możemy pokazać, jak wygląda zależność między obiema
# zmiennymi. Są one przekazane w sposób podziałowy - niskie, średnie i wysokie. pokazuje
# to ogólny trend i pozwala zobaczyć zależności


cor.test(
  RankGW$gses_mean,
  RankGW$UWES_mean,
  method = "spearman",
  use = "complete.obs"
)
#sprawdzanie korelacji pomiędzy GSES a UWES





# REGRESJA LINIOWA 1
# Leaders oraz UWES

kompetencje <- Liders_all %>% 
  select(starts_with("z"))
#utworzenie bazy ze wszystkich czynników Liders

df_model <- data.frame(UWES_mean = Uwes_all$UWES_mean, kompetencje)
#stworzenie bazy z wszystkimi potrzebnymi czynnikami

model_uwes_komp <- lm(UWES_mean ~ ., data = df_model)
#stworzenie regresji liniowej

summary(model_uwes_komp)

vif(model_uwes_komp)
#sprawdzenie zależności zmiennych

par(mfrow = c(2,2))
plot(model_uwes_komp)
# analiza wykresów regresji liniowej

lm.beta(model_uwes_komp)
#standaryzacja współczynników regresji






# REGRESJA LINIOWA 2
# UWES, leaderzy(mean) oraz industry

bazaR2 <- data.frame(
  UWES_mean = Uwes_all$UWES_mean,
  Liders = Liders_all$Liders_mean,
  Industry = baza$industry
)
# stworzenie bazy pod regresję

bazaR2Regresja <- bazaR2%>%
  filter(Industry !="Nie dotyczy")
#odfiltrowanie “Nie dotyczy”

model_uwes_industry <- lm(UWES_mean ~ .*Industry,data = bazaR2Regresja)
#stworzenie regresji liniowej 

summary(model_uwes_industry)
#podsumowanie wyników

vif(model_uwes_industry)
#sprawdzenie zależności zmiennych

vif(model_uwes_industry,type = 'predictor')
#sprawdzenie zależności zmiennych z predyktorem

shapiro.test(residuals(model_uwes_industry))
#sprawdzenie rozkładu wyników

lm.beta(model_uwes_industry)
#standaryzacja współczynników regresji

par(mfrow=c(2,2))
plot(model_uwes_industry)
#analiza wykresów regresji liniowej


# REGRESJA LINIOWA 3
#UWES, leaderzy(z1,z2,z3) oraz industry

Liderzy3 <- Liders_all%>%
  select(Liders_z1,Liders_z2,Liders_z3)
#utworzenie bazy ze średniej z wyników z1,z2,z3

bazaR3 <- data.frame(
  UWES_mean = Uwes_all$UWES_mean,
  Liderzy3,
  Industry = baza$industry
)
#stworzenie bazy pod regresję

bazaR3Regresja <- bazaR3%>%
  filter(Industry !="Nie dotyczy")
#odfiltrowanie “Nie dotyczy”

model2_uwes_industry <- lm(UWES_mean ~ .*Industry,data = bazaR3Regresja)
#stworzenie regresji liniowej 

summary(model2_uwes_industry)
#podsumowanie wyników

vif(model2_uwes_industry)
#sprawdzenie zależności zmiennych

vif(model2_uwes_industry,type = 'predictor')
#sprawdzenie zależności zmiennych z predyktorem

cor(Liders_all[, c("Liders_z1", "Liders_z2", "Liders_z3")])
#sprawdzenie korelacji dla poszczególnych zmiennych

shapiro.test(residuals(model2_uwes_industry))
#sprawdzenie rozkładu wyników

lm.beta(model2_uwes_industry)
#standaryzacja współczynników regresji

par(mfrow=c(2,2))
plot(model2_uwes_industry)
#analiza wykresów regresji liniowej




# REGRESJA LINIOWA 4
#UWES, leaders, GSES oraz industry

gses_all_2regresja <- baza%>%
  select(.,starts_with("GS"))
#stworzenie zmiennej dla tylko “GS”

gses_all_2regresja <- gses_all_2regresja %>% 
  mutate(across(1:6, ~case_match(.,
                                 "Wcale nieprawdziwe" ~ 1,
                                 "Raczej nieprawdziwe" ~ 2,
                                 "Raczej prawdziwe" ~ 3,
                                 "Całkowicie prawdziwe" ~ 4,
                                 .default = NA_real_
                                 
  )))
#wykonanie zmiany danych jakościowych na liczbowe, aby były podobne do pozostałych

gses_all_2regresja <- gses_all_2regresja %>%
  mutate(gses_sum = rowSums(.))
#podsumowanie każdej wartości GSES

baza_2_regresja <- data.frame(
  UWES = Uwes_all$UWES_mean,
  Liders = Liders_all$Liders_mean,
  GSES = gses_all_2regresja$gses_sum,
  Industry = baza$industry
)
#utworzenie bazy do regresji liniowej

baza_2_regresja <- baza_2_regresja%>%
  na.omit()
#usunięcie wyników NA, ale zachowanie niewykazanego miejsca pracy

baza_2_regresja1 <- baza_2_regresja%>%
  filter(Industry !="Nie dotyczy")%>%
  #slice(-c(244,561,368))%>%
  na.omit()
#usunięcie wyników NA z całej bazy oraz usunięcie nie wykazanego miejsca pracy

model_regresja_1 <- lm(UWES ~ Liders + GSES + Industry,data = baza_2_regresja)
#stworzenie regresji liniowej 

summary(model_regresja_1)
#podsumowanie wyników

model_regresja_2 <- lm(UWES ~ Liders + GSES + Industry,data = baza_2_regresja1)
#stworzenie regresji liniowej 

summary(model_regresja_2)
#podsumowanie wyników

vif(model_regresja_2)
#sprawdzenie zależności zmiennych

shapiro.test(residuals(model_regresja_2))
#sprawdzenie rozkładu wyników

lm.beta(model_regresja_2)
#standaryzacja współczynników regresji

par(mfrow=c(2,2))
plot(model_regresja_2)
#analiza wykresów regresji liniowej

#Z ciekawości usunąłem rekordy 561,368 i 244 (linia 576), jednak nie zmieniło to drastycznie 
#wyników, więc postanowiłem zostać przy początkowym stanie(z tymi 3)

