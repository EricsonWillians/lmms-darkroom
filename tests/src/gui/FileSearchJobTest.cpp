/* SPDX-License-Identifier: GPL-2.0-or-later */

#include <QFile>
#include <QSignalSpy>
#include <QTemporaryDir>
#include <QTest>

#include "FileSearchJob.h"

class FileSearchJobTest : public QObject
{
	Q_OBJECT

private slots:
	void findsAudioWithDotsInName()
	{
		QTemporaryDir directory;
		QVERIFY(directory.isValid());
		for (const auto& name : {"kick.01.WAV", "kick.txt", "snare.wav"})
		{
			QFile file(directory.filePath(name));
			QVERIFY(file.open(QIODevice::WriteOnly));
		}

		lmms::gui::FileSearchJob job;
		QSignalSpy matches(&job, &lmms::gui::FileSearchJob::foundMatch);
		QSignalSpy finished(&job, &lmms::gui::FileSearchJob::finished);
		job.search({.filter = "kick", .paths = {directory.path()},
			.extensions = {"*.wav"}, .dirFilters = QDir::AllEntries | QDir::NoDotAndDotDot});
		QTRY_COMPARE_WITH_TIMEOUT(finished.count(), 1, 5000);
		QCOMPARE(matches.count(), 1);
		QCOMPARE(matches.front().front().toString(), directory.filePath("kick.01.WAV"));
	}
};

QTEST_GUILESS_MAIN(FileSearchJobTest)
#include "FileSearchJobTest.moc"
