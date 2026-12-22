package ph.fdg.feis.mpreviewer.data

import kotlinx.serialization.builtins.ListSerializer
import kotlinx.serialization.builtins.MapSerializer
import kotlinx.serialization.builtins.serializer
import ph.fdg.feis.mpreviewer.data.db.QuestionEntity
import ph.fdg.feis.mpreviewer.data.db.QuestionSetEntity
import ph.fdg.feis.mpreviewer.data.db.SourceEntity
import ph.fdg.feis.mpreviewer.data.db.TopicEntity
import ph.fdg.feis.mpreviewer.data.pack.ColumnJson
import ph.fdg.feis.mpreviewer.data.pack.PackOption
import ph.fdg.feis.mpreviewer.data.pack.PackQuestion
import ph.fdg.feis.mpreviewer.data.pack.PackRef
import ph.fdg.feis.mpreviewer.data.pack.PackSet
import ph.fdg.feis.mpreviewer.data.pack.PackSource
import ph.fdg.feis.mpreviewer.data.pack.PackSubtopic
import ph.fdg.feis.mpreviewer.data.pack.PackTopic
import ph.fdg.feis.mpreviewer.domain.AnswerOption
import ph.fdg.feis.mpreviewer.domain.Question
import ph.fdg.feis.mpreviewer.domain.SourceRef
import ph.fdg.feis.mpreviewer.domain.Topic

private val stringList = ListSerializer(String.serializer())
private val stringMap = MapSerializer(String.serializer(), String.serializer())
private val optionList = ListSerializer(PackOption.serializer())
private val refList = ListSerializer(PackRef.serializer())
private val subtopicList = ListSerializer(PackSubtopic.serializer())

fun PackTopic.toEntity(order: Int) = TopicEntity(
    id = id, code = code, title = title, weightPercent = officialWeightPercent, description = description,
    subtopicsJson = ColumnJson.encodeToString(subtopicList, subtopics), sortOrder = order,
)

fun PackSource.toEntity() = SourceEntity(
    id = id, sourceType = sourceType, title = title, issuer = issuer, edition = edition, url = url,
    accessedAt = accessedAt, copyright = copyright, verificationStatus = verificationStatus,
    verificationNote = verificationNote,
)

fun PackQuestion.toEntity(packVersion: Int) = QuestionEntity(
    id = id, topicId = topicId, subtopic = subtopic, tagsJson = ColumnJson.encodeToString(stringList, tags),
    difficulty = difficulty, classification = classification, questionText = questionText,
    optionsJson = ColumnJson.encodeToString(optionList, options), correctOption = correctOption,
    explanation = explanation, distractorNotesJson = ColumnJson.encodeToString(stringMap, distractorNotes),
    givenDataJson = ColumnJson.encodeToString(stringList, givenData),
    assumptionsJson = ColumnJson.encodeToString(stringList, assumptions), formula = formula,
    solutionStepsJson = ColumnJson.encodeToString(stringList, solutionSteps), sourceId = sourceId,
    sourceLocator = sourceLocator, sourceQuote = sourceQuote,
    secondaryRefsJson = ColumnJson.encodeToString(refList, secondaryRefs), provenanceNote = provenanceNote,
    provenanceLabel = provenanceLabel, reviewStatus = reviewStatus, reviewerName = reviewer?.name,
    reviewerRole = reviewer?.role, lastVerifiedAt = lastVerifiedAt, contentVersion = contentVersion,
    sourceType = sourceType, sourceTitle = sourceTitle, sourceEdition = sourceEdition, sourceUrl = sourceUrl,
    sourceAccessedAt = sourceAccessedAt, sourceVerification = sourceVerification, active = true,
    packVersion = packVersion,
)

fun PackSet.toEntity(order: Int) = QuestionSetEntity(
    id = id, title = title, description = description, kind = kind, selectionMode = selection.mode,
    questionIdsJson = ColumnJson.encodeToString(stringList, selection.questionIds),
    topicIdsJson = ColumnJson.encodeToString(stringList, selection.topicIds),
    timeLimitMinutes = timeLimitMinutes, shuffleQuestions = shuffleQuestions, shuffleOptions = shuffleOptions,
    active = true, sortOrder = order,
)

fun QuestionEntity.toDomain() = Question(
    id = id, topicId = topicId, subtopic = subtopic, tags = ColumnJson.decodeFromString(stringList, tagsJson),
    difficulty = difficulty, classification = classification, text = questionText,
    options = ColumnJson.decodeFromString(optionList, optionsJson).map { AnswerOption(it.key, it.text) },
    correctKey = correctOption, explanation = explanation,
    distractorNotes = ColumnJson.decodeFromString(stringMap, distractorNotesJson),
    givenData = ColumnJson.decodeFromString(stringList, givenDataJson),
    assumptions = ColumnJson.decodeFromString(stringList, assumptionsJson), formula = formula,
    solutionSteps = ColumnJson.decodeFromString(stringList, solutionStepsJson), sourceId = sourceId,
    sourceLocator = sourceLocator, sourceQuote = sourceQuote,
    secondaryRefs = ColumnJson.decodeFromString(refList, secondaryRefsJson).map { SourceRef(it.sourceId, it.locator, it.sourceTitle) },
    provenanceNote = provenanceNote, provenanceLabel = provenanceLabel, reviewStatus = reviewStatus,
    reviewerName = reviewerName, reviewerRole = reviewerRole, lastVerifiedAt = lastVerifiedAt,
    contentVersion = contentVersion, sourceType = sourceType, sourceTitle = sourceTitle,
    sourceEdition = sourceEdition, sourceUrl = sourceUrl, sourceAccessedAt = sourceAccessedAt,
    sourceVerification = sourceVerification, active = active,
)

fun TopicEntity.toDomain() = Topic(id, code, title, weightPercent, description)

fun QuestionSetEntity.questionIds(): List<String> = ColumnJson.decodeFromString(stringList, questionIdsJson)
fun QuestionSetEntity.topicIds(): List<String> = ColumnJson.decodeFromString(stringList, topicIdsJson)
