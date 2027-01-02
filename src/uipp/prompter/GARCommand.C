/***********************************************************************/
/* Open Visualization Data Explorer                                    */
/* (C) Copyright IBM Corp. 1989,1999                                   */
/* ALL RIGHTS RESERVED                                                 */
/* This code licensed under the                                        */
/*    "IBM PUBLIC LICENSE - Open Visualization Data Explorer"          */
/***********************************************************************/

#include <dxconfig.h>
#include "../base/defines.h"



#include <Xm/Xm.h>

#include <sstream>

#include "NoUndoCommand.h"
#include "GARApplication.h"
#include "GARCommand.h"
#include "GARMainWindow.h"
#include "ButtonInterface.h"
#include "OpenFileDialog.h"
#include "SADialog.h"
#include "CommentDialog.h"
#include "../base/WarningDialogManager.h"

using namespace std;

const char *const GARCommand::DefaultResources[] =
{
        NULL
};

GARCommand::GARCommand(const char*   name,
                         CommandScope* scope,
                         boolean       active,
                         GARMainWindow* gmw,
			 int option):NoUndoCommand(name,scope,active)
{
	this->gmw = gmw;	
	this->option = option;	
}

boolean GARCommand::doIt(CommandInterface *)
{
    GARMainWindow *gmw = this->gmw;
    char	  *fname;
    unsigned long mode;
    int dirty;
    std::stringstream tmpstr;

    switch (this->option)
    {
	case GARMainWindow::SAVE:
	    fname = gmw->getFilename();
	    gmw->saveGAR(fname);
	    delete fname;
	    break;
	case GARMainWindow::SAVE_AS:
	    gmw->save_as_fd->post();
	    break;
	case GARMainWindow::CLOSE_GAR:
	    gmw->unmanage();
	    break;
	case GARMainWindow::CLOSE:
	    break;
	case GARMainWindow::COMMENT:
	    gmw->comment_dialog->post();
	    break;
	case GARMainWindow::FULLGAR:
	    {
                dirty = theGARApplication->isDirty();
		if(!gmw->validateGAR(False)) return False;
		gmw->saveGAR(&tmpstr);
		theGARApplication->changeMode(GMW_FULL, &tmpstr);
                if (dirty) theGARApplication->setDirty();
	    }
	    break;
	case GARMainWindow::SIMPLIFY:
                dirty = theGARApplication->isDirty();
		if(!gmw->validateGAR(False)) return False;
		gmw->saveGAR(&tmpstr);
		mode = gmw->getMode(&tmpstr);
		if(mode & GMW_FULL)
		{
		    WarningMessage("Sorry, the prompter can't be simplified");
		    break;
		}
		tmpstr.clear();
		tmpstr.seekg(0, std::ios::beg);
		theGARApplication->changeMode(mode, &tmpstr);
                if (dirty) theGARApplication->setDirty();
	    break;

	default:
	    ASSERT(FALSE);
    }
    return TRUE;
}


