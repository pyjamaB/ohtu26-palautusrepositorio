*** Settings ***
Library         FlaskRobotLibrary.py
Test Setup      New Browser Session

*** Test Cases ***
Etusivu nayttaa kaikki pelimuodot
    ${page}=    Open Home Page
    Should Contain    ${page}    Ihminen vastaan ihminen
    Should Contain    ${page}    Ihminen vastaan tekoäly
    Should Contain    ${page}    Ihminen vastaan parannettu tekoäly

Kaksinpeli kirjaa kierroksen
    Start Game    a
    ${page}=    Play Round    k    s
    Should Contain    ${page}    Pelaaja 1 voittaa kierroksen
    Should Contain    ${page}    Kierros 2
    ${status}=    Last Response Status
    Should Be Equal As Integers    ${status}    200

Peli jatkuu kahden voiton jalkeen ja paattyy pelaajan 1 tilanteessa 3-1
    Start Game    a
    FOR    ${index}    IN RANGE    2
        ${page}=    Play Round    k    s
    END
    Should Contain    ${page}    Kierros 3
    Should Not Contain    ${page}    Peli päättynyt
    Play Round    s    k
    ${page}=    Play Round    k    s
    Should Contain    ${page}    Pelaaja 1 voitti ottelun
    Should Not Contain    ${page}    Pelaa kierros
    ${page}=    Play Round    k    s
    Should Contain    ${page}    Peli on jo päättynyt
    Should Contain    ${page}    <strong>3</strong>

Peli paattyy pelaajan 2 tilanteessa 1-3
    Start Game    a
    FOR    ${index}    IN RANGE    2
        ${page}=    Play Round    s    k
    END
    Should Contain    ${page}    Kierros 3
    Should Not Contain    ${page}    Peli päättynyt
    Play Round    k    s
    ${page}=    Play Round    s    k
    Should Contain    ${page}    Pelaaja 2 voitti ottelun
    Should Not Contain    ${page}    Pelaa kierros

Tekoalypelit kirjaavat kierroksen
    [Template]    Tekoalypeli kirjaa kierroksen
    b
    c

Virheellinen siirto ei muuta pisteita
    Start Game    a
    ${page}=    Play Round    k    virhe
    Should Contain    ${page}    Siirron pitää olla k, p tai s
    Should Contain    ${page}    <strong>0</strong>

Uuden pelin aloitus nollaa tilanteen
    Start Game    a
    Play Round    k    s
    ${page}=    Reset Game
    Should Contain    ${page}    Peli nollattu
    Should Contain    ${page}    Valitse pelimuoto

Selainistuntojen pelitilat ovat erilliset
    ${first_browser}=    New Browser Session
    Start Game    a
    ${first_page}=    Play Round    k    s
    Should Contain    ${first_page}    <strong>1</strong>
    ${second_browser}=    New Browser Session
    ${page}=    Open Home Page
    Should Contain    ${page}    Valitse pelimuoto
    Should Not Contain    ${page}    <strong>1</strong>
    Switch Browser Session    ${first_browser}
    ${page}=    Open Home Page
    Should Contain    ${page}    <strong>1</strong>

Tuntematon pelimuoto hylataan
    ${page}=    Start Game    x
    Should Contain    ${page}    Tuntematon pelimuoto
    Should Contain    ${page}    Valitse pelimuoto

*** Keywords ***
Tekoalypeli kirjaa kierroksen
    [Arguments]    ${game_mode}
    Start Game    ${game_mode}
    ${page}=    Play Round    k
    Should Contain    ${page}    Kierros 2
    Should Contain    ${page}    Kivi
    ${status}=    Last Response Status
    Should Be Equal As Integers    ${status}    200