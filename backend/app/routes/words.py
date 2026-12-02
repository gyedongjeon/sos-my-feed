"""The reader's list of words. With an AI model set up, a word is also explained in the language
of the pages, for the meaning it has in its sentence."""

from fastapi import APIRouter
from pydantic import BaseModel, Field, model_validator

from .. import explanations, words

router = APIRouter(prefix="/api")


class WordInSentence(BaseModel):
    word: str = Field(min_length=1, max_length=100)
    sentence: str = Field(min_length=1, max_length=2000)

    @model_validator(mode="after")
    def word_in_sentence(self):
        self.word, self.sentence = self.word.strip(), self.sentence.strip()
        if not self.word or self.word.lower() not in self.sentence.lower():
            raise ValueError("The word is not in the sentence.")
        return self


class WordToSave(WordInSentence):
    article_url: str = Field(min_length=1, max_length=2000)
    article_title: str = Field(default="", max_length=500)
    # The feed the article came from, by its title.
    source: str = Field(default="", max_length=500)


class Explanation(BaseModel):
    # The word's dictionary form, or that of the phrase it is part of, in the sentence's language.
    headword: str = Field(min_length=1)
    pronunciation: str = ""
    part_of_speech: str = ""
    meaning: str = Field(min_length=1)
    # The whole sentence in the language of the pages; "" when it is already in that language.
    translation: str = ""


class SavedWord(BaseModel):
    id: int
    word: str
    sentence: str
    article_url: str
    article_title: str
    source: str
    saved_at: str
    # In the language of the pages, once the model has explained it there.
    explanation: Explanation | None = None


@router.get("/words", response_model=list[SavedWord])
def list_words() -> list[dict]:
    return words.list_words()


@router.post("/words", response_model=SavedWord, status_code=201)
def save_word(body: WordToSave) -> dict:
    return words.save_word(**body.model_dump())


@router.delete("/words/{word_id}", status_code=204)
def remove_word(word_id: int) -> None:
    words.remove_word(word_id)


@router.post("/words/explain", response_model=Explanation)
def explain_word(body: WordInSentence) -> dict:
    return explanations.explain_word(body.word, body.sentence)
