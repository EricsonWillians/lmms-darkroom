/* SPDX-License-Identifier: GPL-2.0-or-later */

#include <QFile>
#include <QMimeData>
#include <QObject>
#include <QTemporaryDir>
#include <QTest>
#include <QUrl>

#include "StringPairDrag.h"

class LocalAudioDropTest : public QObject
{
	Q_OBJECT

private slots:
	void localFile()
	{
		QTemporaryDir directory;
		QVERIFY(directory.isValid());
		const auto path = directory.filePath("sample with spaces.WAV");
		QFile file(path);
		QVERIFY(file.open(QIODevice::WriteOnly));
		file.close();

		QMimeData data;
		data.setUrls({QUrl::fromLocalFile(path)});
		QCOMPARE(lmms::gui::StringPairDrag::localAudioFile(&data), path);
	}

	void rejectInvalidDrops()
	{
		QTemporaryDir directory;
		QVERIFY(directory.isValid());
		const auto audio = directory.filePath("sample.wav");
		const auto other = directory.filePath("notes.txt");
		for (const auto& path : {audio, other})
		{
			QFile file(path);
			QVERIFY(file.open(QIODevice::WriteOnly));
		}

		QVERIFY(lmms::gui::StringPairDrag::localAudioFile(nullptr).isEmpty());
		QMimeData data;
		QVERIFY(lmms::gui::StringPairDrag::localAudioFile(&data).isEmpty());
		for (const auto& url : {QUrl("https://example.com/sample.wav"),
			QUrl::fromLocalFile(other), QUrl::fromLocalFile(directory.path()),
			QUrl::fromLocalFile(directory.filePath("missing.wav"))})
		{
			data.setUrls({url});
			QVERIFY(lmms::gui::StringPairDrag::localAudioFile(&data).isEmpty());
		}
		data.setUrls({QUrl::fromLocalFile(audio), QUrl::fromLocalFile(audio)});
		QVERIFY(lmms::gui::StringPairDrag::localAudioFile(&data).isEmpty());
	}
};

QTEST_GUILESS_MAIN(LocalAudioDropTest)
#include "LocalAudioDropTest.moc"
