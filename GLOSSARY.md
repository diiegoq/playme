# Listening-history Recommendations

Terms for selecting tracks from a personal Last.fm listening history to build a playlist.

## Language

**Listening history**:
A collection of **Scrobbles** associated with a listener.
_Avoid_: library

**Scrobble**:
A recorded listening event for a **Track**, including when it was heard.
_Avoid_: play

**Track**:
A musical recording identified in the listening history by its artist and title; differences in capitalization or surrounding whitespace do not make a different **Track**.
_Avoid_: song

**Seed track**:
A **Track** chosen as the reference for finding related tracks.
_Avoid_: seed song

**Listening neighborhood**:
The set of **Scrobbles** for other **Tracks** recorded within 30 minutes before or after a particular **Scrobble** of the **Seed track**.
_Avoid_: session

**Candidate track**:
A **Track** in the **Listening history** that may be included in a recommendation, other than the **Seed track**.
_Avoid_: result

**Recommendation**:
A **Candidate track** ranked for how often it appears in the **Listening neighborhood** of the **Seed track**, with more recent neighborhoods carrying more weight.
_Avoid_: similar song
