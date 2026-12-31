/***********************************************************************/
/* Open Visualization Data Explorer                                    */
/* (C) Copyright IBM Corp. 1989,1999                                   */
/* ALL RIGHTS RESERVED                                                 */
/* This code licensed under the                                        */
/*    "IBM PUBLIC LICENSE - Open Visualization Data Explorer"          */
/***********************************************************************/

#include <dxconfig.h>
#include <vector>
#include "../base/defines.h"






#include <stdio.h>

#include "DXStrings.h"
#include "DXApplication.h"
#include "OpenNetworkDialog.h"
#include "OpenNetCommentDialog.h"
#include "ErrorDialogManager.h"
#include "InfoDialogManager.h"
#include "Network.h"



boolean OpenNetworkDialog::ClassInitialized = FALSE;

const char *const OpenNetworkDialog::DefaultResources[] =
{
        "*dialogTitle:     Open...",
        "*dirMask:         *.net",
        "*helpLabelString: Comments",
        NULL
};

OpenNetworkDialog::OpenNetworkDialog(Widget parent) : 
                       FileDialog("openNetworkDialog", parent)
{
    this->hasCommentButton = TRUE;
    this->netCommentDialog = NULL;

    if (NOT OpenNetworkDialog::ClassInitialized)
    {
        OpenNetworkDialog::ClassInitialized = TRUE;
	this->installDefaultResources(theApplication->getRootWidget());
    }
}
OpenNetworkDialog::OpenNetworkDialog(const char *name, Widget parent) : 
                       FileDialog(name, parent)
{
    this->hasCommentButton = TRUE;
    this->netCommentDialog = NULL;
}

OpenNetworkDialog::~OpenNetworkDialog() 
{
    if (this->netCommentDialog)
	delete this->netCommentDialog;
}

//
// Install the default resources for this class.
//
void OpenNetworkDialog::installDefaultResources(Widget  baseWidget)
{
    this->setDefaultResources(baseWidget, OpenNetworkDialog::DefaultResources);
    this->FileDialog::installDefaultResources( baseWidget);
}
#if 0
void OpenNetworkDialog::unmanage(const char *string)
{
    if (this->netCommentDialog)
	this->netCommentDialog->unmanage();
}
#endif
void OpenNetworkDialog::okFileWork(const char *string)
{
    theDXApplication->getExecCtl()->terminateExecution();
    theDXApplication->openFile(string);
}

void OpenNetworkDialog::helpCallback(Dialog* dialog)
{
#define BUFSIZE UI_YYLMAX 
    char *f = this->getSelectedFileName();
    char buffer[BUFSIZE];
    bool found = false;
    std::vector<char> comment;
    char *netfile = NULL;
    FILE *fp = NULL;
    char *errmsg = "";
    boolean wasEncoded;
 
    if (!f) {
	ModalErrorMessage(this->getRootWidget(),"A file must be selected.");
	goto out;
    }

    netfile = Network::FilenameToNetname(f);

    fp = Network::OpenNetworkFILE(netfile,&wasEncoded,&errmsg);
    if (!fp) {
	ModalErrorMessage(this->getRootWidget(), "%s", errmsg);
	if (errmsg[0]) delete errmsg;
	goto out;
    }

    while (fgets(buffer, BUFSIZE, fp)) {
        char *line = buffer;
        if (EqualSubstring(buffer, "// comment: ", 12)) {
            found = true;
            line += 12;
        } else if (found) {
            break;
        }

        // Only the first chunk of a physical line can contain a marker.
        for (;;) {
            size_t length = strlen(line);
            if (found)
                comment.insert(comment.end(), line, line + length);
            if (!length || line[length - 1] == '\n' || !fgets(buffer, BUFSIZE, fp))
                break;
            line = buffer;
        }
    }
    Network::CloseNetworkFILE(fp,wasEncoded);


    if (!found) {
	ModalInfoMessage(this->getRootWidget(),
		"No comments were found in file %s", netfile);
	goto out;
    }

    if (!this->netCommentDialog) {
	this->netCommentDialog = 
	    new OpenNetCommentDialog(this->getRootWidget());
        this->netCommentDialog->post();
    } else {
	this->netCommentDialog->manage();
    }
    comment.push_back(0);
    this->netCommentDialog->installEditorText(&comment[0]);

out:
    if (f) 	 delete f;
    if (netfile) delete netfile;
}
